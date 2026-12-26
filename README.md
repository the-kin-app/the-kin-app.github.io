# Min — marketing site

Static site (plain HTML/CSS/JS, no build step) served from the domain root.
Deployed via GitHub Pages (`CNAME`). A Cloudflare Worker + D1 handles
waitlist submissions.

## Structure

```
/
├── index.html              Homepage — the long-form landing page, hero headline finishing on a changing word. Side A of the landing A/B
├── b/index.html            Side B of the landing A/B: the homepage with a different hero headline ("a dose of social moment, delivered across your street")
├── c/index.html            Side C (draft): the homepage with an emotional hero — "stop wasting your life on screens. go do something." + min waving
├── pitchdeck/index.html    The public pitch deck — swipeable slides (see below)
├── waitlist/index.html     The scan page — a three-slide banner + one-field signup, all above the fold
├── ads/index.html          The ad landing page — /waitlist/ plus a required school dropdown, and the only page paid social points at (see below)
├── privacy/index.html      The one privacy policy: the min app's, then the website's (waitlist, surveys, forms). Generated: never edit by hand. Run scripts/privacy-from-min.py on legal/privacy-policy.md from the min repo
├── privacy/website.md      The website's part of /privacy/: edit this, then run the script
├── privacy-policy/index.html  Redirect to /privacy/ for old links, such as in welcome emails already sent
├── helsinki/index.html     Helsinki city page (draft, noindex): a copy of the homepage with Helsinki words, made by scripts/build-helsinki.py: rerun it when the homepage changes. Release steps in its top comment
├── venues/index.html       Venue page (draft, noindex), own layout: the offer being set up, who walks in, a day timeline, events you host, in-not-out vs delivery
├── compare/index.html      Meeting people in Helsinki, compared by when you're free (draft, noindex): time ruler, one-tap picker, a card per app. Re-check the other apps' rows before release
├── irl-social-apps/        Category explainer: what an IRL social app is, the four kinds (draft, noindex)
├── helsinki/guides/        Hub for the Helsinki guides; each guide is helsinki/<slug>/ (drafts, noindex)
│                           All of the above come from scripts/build-story-pages.py + scripts/guides.json (styles: assets/css/story.css). Add a guide = add an entry to guides.json and rerun. RELEASED = True releases them all
├── qr/index.html           QR code that links to the waitlist
├── llms.txt                min in brief, for AI assistants (llmstxt.org format). Keep in step with the homepage FAQ
├── llms-full.txt           The full description + every FAQ answer in one file, for AI assistants
├── .well-known/brand-facts.json  The same facts as schema.org JSON-LD, linked from the homepage <head>
├── _config.yml             Only there so GitHub Pages' Jekyll publishes .well-known/ (it skips dot-folders)
├── scripts/indexnow.sh     Ping Bing and other IndexNow engines after a change is live
├── survey/pro/index.html   The Pro survey — six questions on what to gate and at what price (see below)
├── survey/v2/index.html    The IRL activities survey — anonymous, nine pages, posts to POST /survey/v2 (spec: min/surveys/user survey.md)
├── qrgenerator/index.html  QR workbench — makes the poster tracking codes (see below)
├── assets/
│   ├── css/
│   │   ├── tokens.css       Design tokens (colors, type, spacing, radius) ← mirrors KinTokens.swift / Figma `Kin tokens`
│   │   ├── base.css         Reset, document defaults, layout primitives
│   │   ├── components.css   Reusable UI blocks (card, form, buttons, hero, prose, qr…)
│   │   ├── landing.css      Homepage only (does not load base/components)
│   │   ├── pitchdeck.css    Deck paging + per-slide figures; loads on top of landing.css
│   │   ├── qrgenerator.css  The QR workbench + its print sheet
│   │   ├── offer-card.css   The survey's offer card (/survey/v2/)
│   │   ├── activity-card.css  /c/ only: the Figma offer card, one per coverflow slot
│   │   ├── offer-flow.css   /c/ only: the coverflow that places the offer cards
│   │   ├── pro-survey.css   The Pro survey's tick grids + the question 5 read-back; loads on top of business.css and survey.css
│   │   ├── waitlist.css     The waitlist card, form and inputs; loads on top of landing.css
│   │   ├── ads.css          /ads only: the school select and its two-row form; loads on top of waitlist-hero.css
│   │   └── waitlist-hero.css  The waitlist's three-slide banner + its no-scroll layout
│   ├── js/
│   │   ├── waitlist-hero.js The waitlist banner (auto-advance, swipe, dots)
│   │   ├── waitlist-form.js The one signup implementation — /, /waitlist/ and /ads/ all post through it
│   │   ├── scan-attribution.js  Reads ?l/?a/?p/?v/?s off a scan, reports the arrival, feeds the form
│   │   ├── qr-encode.js     QR encoder — byte mode, versions 1–10, no dependencies
│   │   ├── qr-style.js      Draws an encoded grid as a Min-styled SVG
│   │   ├── qrgenerator.js   The workbench page: controls, print sheet, SVG/PNG/ZIP export
│   │   ├── offer-flow.js    /c/ only: steps the coverflow (auto, swipe, keys, dots)
│   │   ├── pro-survey.js    The Pro survey: the three tick grids, the question 5 read-back, submit
│   │   ├── press.js         The submerge button press (shared by every page)
│   │   ├── min.js           Min himself: anatomy, the 5s morph loop, the gaze (shared)
│   │   ├── landing.js       Homepage: colour ramp, reveals, typewriter, constellation
│   │   ├── landing-scene.js WebGL atmosphere (three.js, ES module) — homepage + deck
│   │   └── pitchdeck.js     Deck: paging, palette, the ring's on-entry timeline
│   ├── img/
│   │   ├── Logo/            The Figma exports, as delivered (flat black / flat white / resin, SVG + PDF)
│   │   ├── min-logo-flat.svg       Flat ink wordmark — poster, /qr/, schema.org, QR badge
│   │   ├── min-logo-flat-white.svg Flat wordmark for dark grounds
│   │   ├── min-logo-resin.svg      The resolved resin lockup — used where glass can't be cast (print deck)
│   │   ├── min-letters-mask.svg    Wordmark minus the i-dot; masks the glass hero logo
│   │   ├── card.svg         Waitlist card vector (Figma export)
│   │   ├── bg-world.jpg     The world — the app's own warm backdrop (far + near plates, composited)
│   │   └── bg-waitlist.jpg  Previous hero photo (unused; kept for reference)
│   └── favicon.svg          Placeholder favicon
└── CNAME
```

All asset paths are **absolute** (`/assets/...`), so pages work at any depth.

## Design system & the Figma → code workflow

The site is token-driven so a designer can own the visual layer without
touching page markup:

1. **Tokens are the single source of truth.** Every color, font size, spacing
   step, and radius lives in `assets/css/tokens.css` as a CSS custom property.
   They mirror the app's `KinTokens.swift` (and through it the Figma `Min
   tokens` collection) 1:1, with `/` becoming `-`: `color/ink/primary` →
   `--ink-primary`, `resin/pebble` → `--resin-pebble`. The old
   `--color-*` names are kept at the foot of the file as aliases onto the new
   ones, so existing pages re-theme without a rename pass; they are there to
   be deleted, not extended.
2. **Components reference only tokens** — never hard-coded values. Class names
   in `components.css` (`.card`, `.btn`, `.input`, `.segmented`, `.hero__*`,
   `.prose`) each correspond to a Figma component of the same name.
3. **To re-theme:** export updated variable values from Figma and paste them
   into `tokens.css`. No other file needs to change.
4. **To restyle a component:** edit its block in `components.css`.
5. **New component from Figma:** add its class to `components.css` using
   existing tokens, then use the class in the relevant page.

When generating code from Figma (Figma → code / Dev Mode / MCP), map the
output onto these tokens and component classes rather than emitting inline
styles, so everything stays consistent and maintainable.

### Replacing assets

- `assets/img/Logo/` and `assets/img/card.svg` come straight from the Figma
  "Waitlist (using components)" frame. Re-export and drop in at the same paths
  to update them; `assets/favicon.svg` is still a placeholder.
- `assets/img/bg-world.jpg` is the app's own backdrop — `kin-bg-far` +
  `kin-bg-near` from `kin-app-designs`, composited over `--world-grad1` and
  flattened. Regenerate it from those plates rather than editing it.

## The homepage (`/`)

A long-form scroll narrative lit by one moving light source: it opens at the
back of the cave (`#2A2320 → #463A31`), breaks into daylight
(`#D6C5AC → #F0EBE2`) at the moment Min leaves the wordmark, and returns to the
cave at the closer — the app's world, seen end to end. It uses
`tokens.css` but not `base.css` / `components.css` — it has its own stylesheet
so it can't drag the rest of the site around.

### Brand rules it is built to

From `kin/samppa/creative direction` and the Min Figma file. These are
constraints, not preferences — a "cool" landing page that breaks them is off
brand:

- **Materials, not effects.** Every surface is the one optical resin — a
  *thick translucent object*, not a tinted sheet: heavy `backdrop-filter` so the
  fog reads through it, `--edge-resin` for the lit top and dimmer bottom edges,
  `--bloom-resin` for the light trapped inside, and a specular sweep layered
  into the `background` itself. Because the material is a pale wash, a resin
  object carries dark ink in *both* lighting conditions and never re-themes —
  exactly how the Figma dark-gradient onboarding card behaves. Dark mode is the
  same identity lit from deeper in the cave, never a black void.
  - Anything sitting *on* an object is a **well sunk into it** (inset shadow, no
    border) rather than another pebble stacked on top. Same reason the nav's CTA
    is an inset well: an object inside an object reads as flat sheets.
  - The closer has **no card at all** — the closing line stands in the open air
    and the button is the only object, so the ending doesn't flatten.
- **Optics, not glow.** Real depth of field: each point's circle of confusion
  grows with its distance from the focal plane, and the ones near focus get a
  small hot core. Everything is *normal*-blended and fogged by depth
  (`fogAmount()`, shared by dots and threads) — additive neon bloom, radar grids
  and HUD lines are gone, since "excessive glow", "RGB lighting", "cyberpunk"
  and "gaming UI" are all on the explicit avoid list. On top of the WebGL there
  are three CSS fog banks drifting on 68–96s loops; you should never be able to
  point at one. Fine film grain is on the approved list and stays.
- **Surface tension, not springs.** Connection is shown two ways: people who
  drift close *gather* — pull fades out at very short range so pairs settle
  **touching** rather than collapsing through each other — and **thin threads of
  light** stretch between them, each with a soft pulse travelling end to end.
  Threads are 1px by definition in WebGL and vanish completely into fog, which
  is what keeps a whole field of them delicate instead of a network graph.
- **The reveal recipe is the Figma splash handoff's, to the number:** opacity
  0→1, scale 1.06→1, y +8→0, blur 5→0, `--duration-emergence` on
  `--ease-emergence`, cascaded `--stagger-cascade` apart. One after another,
  never a simultaneous bloom.
- **Min is the dot of the lowercase i.** He is already in the logo. The hero
  letterforms are **cast glass** — `min-letters-mask.svg` (the wordmark minus the
  i-dot) masking a `backdrop-filter`, so the environment blurs *through* them —
  and Min occupies the dot's exact position (60.08% / 13.68% of the 138×68 box).
  He only detaches at the `#dawn` beat, so the visitor feels they discovered him
  rather than being introduced to a mascot.
  - **He is a creature, not a pebble.** A dome body cast in warm opal resin and
    lit from the inside, a short flappy ear at each shoulder, two foot nubs,
    two hot eyes. The light sits low and centred, because that is where it is
    trapped; the dome above it stays milky.
    - **His eyes sit high**, a little above his middle, per the turnaround
      sheet. Drawn low in the belly he reads as bottom-heavy and sad; up there
      the dome above them becomes forehead and the light pooling below becomes
      a body. `EYE` in `min.js` is the one place that position lives.
    - **The ears are ears, not arms** — short flaps at the shoulder, angled
      down and out, straddling the eye line and stopping there. The sort of
      thing that can become a wave, a point or a wing when he needs one. Run
      one down toward his feet and it stops reading as an ear.
  - **He carries the accent only in the small flat mark.** At any real size he
    is warm opal resin — the violet belongs to the logo's i-dot, not to him.
  - His body is **generated, not drawn** (`bodyPath()` / `earPath()`), morphing
    on an **exact 5s loop** — every harmonic is a whole multiple of the loop
    frequency, which is what makes it seamless rather than nearly-seamless.
    - The silhouette is a list of **anchor points with a stiffness weight** each,
      not a radius function: feet are not a harmonic, they have to be authored.
      The dome breathes at full amplitude and the feet barely move, because a
      creature whose feet wobbled like its head would read as a jelly.
    - The ears **bend, they do not swing**: every point rotates by the sway
      angle scaled by its distance from the root, so the tip travels furthest
      and the flap curves along its length. One angle for the whole outline is
      a paddle on a hinge. They also **trail the body by a beat**.
    - The whole figure **squashes and stretches conserving volume**, scaled
      about his feet rather than his centre — he settles onto the ground, he
      does not shrink toward his middle.
    - His eyes carry a slow 5s glow. **He never blinks.** Gaze follows the
      cursor with inertia.
  - Min is stamped into each host as real DOM by `minFigure()`. An `<svg><use>`
    would clone him into a shadow tree where per-instance CSS and gaze can't
    reach, and every copy would share one morph phase.
- **The accent never arrives alone.** The violet is always mixed live under the
  cursor (`--gradient-interactive`), pale into deep, so no surface is a slab of
  one accent. It appears on the i-dot in the flat mark, on the primary CTA, on
  Kinka, and on a pair in the field that has actually found each other.
  **Violet is the only cool note in Min** — that is precisely why it reads as
  the accent, and why the ink is warm (`#23211E`) rather than cool graphite.
- **Buttons are pressable objects.** Press → the object *submerges*: sinks 3px,
  goes almost clear, drops its blur to 3px (wet), and keeps only a thin bright
  edge and its label — which switches to the page ink, because the material it
  was printed on is no longer there. A ripple spreads from the contact point.
  Release → it surfaces and the pale-into-deep violet fill floods in to say it's
  active. Layer order matters here: the fill sits at `z-index: 0` (*above* the
  element's own background, or the resin wash hides it) and labels are wrapped
  in `.btn__label` spans, since a bare text node can't be lifted above it.
- **Type** is `--font-rounded` (SF Pro Rounded, per the comps; `ui-rounded` on
  Apple platforms, Nunito as the web fallback) at Semibold — not bold, not black.

> **Accent history.** `Brand Book.md` once named the accent as *Coral Red /
> Vermilion / Poppy*, and the site shipped `#c15cdb` magenta for a while. Both
> are superseded: the app's settled tokens give **one** accent, violet
> `#C9A8E0`, at three levels. If it ever moves again it is a one-line change to
> `--violet` — nothing else hardcodes it.

### How it holds together

- **`--bg` and `--ink` are runtime variables.** `landing.js` lerps them along a
  colour ramp keyed to scroll progress; rules and hairlines are `color-mix`ed
  from `--ink`, so they re-theme for free. Resin surfaces deliberately sit
  *outside* the ramp — one material, both lighting conditions.
- **The loop section is an actual loop.** Four stations in a diamond grid
  around a dashed ring, with Kinka orbiting it — the orbit is a rotating
  container, not path maths, so it stays perfectly circular at any size. Below
  860px the ring disappears and the diamond straightens into an ordered list
  with the hub promoted to its heading, because a cramped diamond stops being a
  diagram.
- **The ramp's keyframes are derived from real section offsets**, not hardcoded
  fractions — so editing copy can't drift the sunrise into the middle of a
  paragraph. Rebuilt on resize.
- **`#dawn` and `#closer` are deliberately over-tall.** The two moments where
  `--bg` and `--ink` cross over are unavoidably low-contrast, so each is parked
  in a window where the screen holds no copy at all. **These windows are
  measured, not guessed** — `buildRamps()` records the current numbers (the dawn
  line clears at +0.554vh, the next copy enters at +0.77vh). If you change
  either section's height or padding, re-measure and retarget the flip, or the
  crossover lands on live text at ~2:1 contrast.
- **The nav opts out of the ramp entirely** — it's on screen at every scroll
  position, including both crossovers, so it keeps its own resin chrome and its
  own fixed graphite ink regardless of what the page is doing.
- **The WebGL atmosphere is a bonus, never a dependency.** three.js loads from a
  CDN via import map; if the fetch fails, or the visitor prefers reduced motion,
  the canvas is removed and the page still reads correctly.
- **New tokens are additive.** `tokens.css` gained the brand environments,
  `--gradient-resin`, resin shadows/blur, `--radius-pebble` / `--radius-resin`,
  `--font-rounded`, and the emergence timings. No existing value changed, so the
  other pages render exactly as before. They could adopt `--font-rounded` and
  the resin material next.

The previous single-screen splash (logo + tagline + CTA, built on
`base.css` / `components.css`) is still in git history if it's ever wanted
back — it was the `index.html` at commit `c8ffe30`.

## The pitch deck (`/pitchdeck`)

The public, short version of the pitch — eight slides, built out of the same
material system as the homepage rather than exported from a slide tool. It
loads `landing.css` first and `pitchdeck.css` on top, so a surface that needs
to be an object is `.resin`, a person is a `.blob`, a button is a `.btn`, and
Min is Min. The source of the outline is
`kin/Business/pitch deck (public).md`.

`pitchdeck/CLAUDE.md` is the working context for the deck — the invariants,
the add-a-slide template, and the preview/screenshot recipe. Read that before
editing in there.

**Editing it is markup, not code.** One `<section class="slide">` is one
slide; the toolbar, the dots, the counter, the progress hairline and the
palette all build themselves from what's in the document.

| Attribute / hook | What it does |
| --- | --- |
| `data-title` | the slide's name in the toolbar dot's tooltip |
| `data-bg` | that slide's background colour |
| `<p class="slot">` | **your space** — one empty paragraph per slide. Type into it and it appears; `.slot:empty` is `display: none`, so an unused one doesn't exist |
| `class="rise" data-delay="n"` | joins the emergence cascade, `n` steps in |

- **Paging is native, and it turns with the device.** The deck is a
  `scroll-snap` track — sideways on a desktop, **downwards on a phone**, the
  gesture each one already has — so swiping is the browser's own. The axis is
  a CSS decision at the 760px breakpoint; `pitchdeck.js` reads the same
  `matchMedia` query, so that number lives in both files and has to stay in
  step. The script only adds the keyboard (arrows, space, Home/End), a
  vertical wheel → page translation for the sideways track, the toolbar and a
  `#3`-style hash you can link to. Without it you can still drag through
  every slide.
- **The light moves with your thumb.** Each slide's `data-bg` is a stop on
  the same ramp the homepage scrolls through — cave, cave floor, first light,
  daylight, cave again — and the mix follows the scroll position rather than
  the settled slide, so the room changes *while* you swipe. `--ink` still
  picks itself by contrast, so a new slide colour needs no second edit.
  Check any colour you add: it wants ≥ 5:1 against one of the two inks.
- **Only the slide you're on is live.** The rest are `inert` — eight slides'
  worth of links in the tab order would scroll the track out from under a
  keyboard user — and the looping figures are gated on `.is-active`, so
  nothing animates off screen.
- **Slide 3 is the three shifts, and the hairlines that join them.** Three
  cards rise in order, the lines under them draw down into one point, and the
  payoff lands last — the argument in the order you'd say it out loud. The
  cards are hollows rather than `.resin`, because resin forces dark ink and
  this slide's cave brown is the mid-tone trap.
- **The ring on slide 4 is the homepage's `#dawn` figure**, geometry and CSS
  untouched. A slide has no scroll to scrub, so `ring()` plays the same
  `--in` / `--cold` / `--warm` values on a 4.2s timeline on entry instead.
- **Slide 5 is where the demo film goes.** There's a commented-in snippet in
  the markup: drop the video in place of the three `.beat__stage` figures.
- **Min lives in `min.js` now**, imported by both the landing page and the
  deck, so there is one Min and not two that drift apart. Nothing about his
  behaviour changed in the move.

Slides fit one screen by construction (type is clamped against `svh` as well
as `vw`, and the phone breakpoint drops the beats' sentences and shortens the
figures). On the **sideways** track a slide that outgrows the viewport anyway
scrolls inside itself instead of clipping, and the wheel handler notices and
lets that scroll happen rather than paging. On the **vertical** track it
can't: the deck owns the up-down gesture there, so slides are
`overflow: hidden` and the phone rules have to keep them inside one screen —
worth re-checking at 390×844 if you add copy to a slide.

## The QR generator (`/qrgenerator`)

Makes the codes that go on the printed posters and cards. Every one carries a
QR pointing at `api.hellomin.app/<location>/<asset>/<design>`, or
`api.hellomin.app/<asset>/<design>` for artwork that has no location — the
**Worker's** host, not the site's. The Worker counts that scan, draws a side of the landing
A/B and forwards to `hellomin.app/?l=&a=&p=&v=a&s=` or
`hellomin.app/waitlist/?l=&a=&p=&v=b&s=`, which is how `/admin/posters` knows
which artwork worked, on what it was printed, where, and which of the two
landing pages it was read on. A code aimed at `hellomin.app/<location>/…`
instead just 404s on Pages and counts nothing, so the page flags that shape
as an error rather than a warning. **The codes are measurement instruments** — the
location, asset and design lists in `assets/js/qrgenerator.js` — including each
asset's `located` flag — must match
`min-waitlist-worker src/index.js`, or a scan lands on the fallback redirect and the
scoreboard row it should have filled stays empty. Adding a design or an asset
type is an edit in both files.

### The asset type

`<asset>` is `poster` or `card`, and it is a **dimension of the measurement,
not a label**. A poster is walked past by hundreds; a card is handed to one
person. The same design converts at rates that have no meaningful average, so
the Worker keys every count on the (asset, design) pair and the two are never
pooled.

### The location is an optional leading segment

A poster hangs on a wall, and **which wall is half of what it measures** — the
same design pulls different numbers off a hospital corridor and a university
foyer, which is the reason to put one in both. So a poster is one code per
location per design: 12 × 7 = 84 codes.

A card is handed over. It has no wall, it travels in a pocket, and the place it
changed hands says nothing anyone could act on. Recording one would put an
invented dimension in every scoreboard looking exactly like a measurement. So a
card is **one code per design, with no location at all** — `/card/unclemin` and
`/card/help`, two codes, and the same file is the one to print wherever the
cards are going. 86 codes in a full print run.

Two segments are told apart by what the first one is: an asset type means
`/<asset>/<design>`, a location means the pre-2026-09-22 `/<location>/<design>`.
No slug is ever both — the Worker throws at startup if that changes, because
the day somebody adds a location called `card` every card scan would quietly be
filed as a poster in a place of that name.

**Cards printed before 2026-09-22 carry `/<location>/card/<design>`.** They keep
counting: the Worker reads the location off the path and then drops it, rather
than refusing the scan. Paper cannot be reissued. The generator flags that shape
and tells you the locationless URL to print instead.

Each asset type owns its own design list: posters are `unclesam`,
`unclesam-footer`, `happy`, `trump`, `nirvana`, `wanted` and `halloween`; cards are `unclemin` and `help`.
Posters also have `halloween-event`, `gta` and `survey`, which carry `to:` because
the Worker sends them somewhere other than the landing page (`OUTBOUND` in the
Worker): Instagram for the first two, and the IRL activities survey at `/survey/v2/`. They are
counted by location in their own table and never in a signup conversion rate.
The survey one arrives with `?src=poster&l=&p=`, which the survey sends on, so
the dashboard can set finished surveys against scans per place. The lists are
disjoint today, but nothing depends on that — two asset types may share a
design slug, and if they ever do they stay separate cells everywhere
downstream, including in the filenames the generator exports, so a card and a
poster of one design cannot overwrite each other in a download folder. The pair
is the key, never the design on its own.

**Codes printed before 2026-09-22 have no asset segment**, and
`api.hellomin.app/<location>/<design>` resolves to a poster permanently. Paper
on a wall cannot be reissued. The generator recognises the short form, warns
that it is only correct for already-printed artwork, and never mints another.

The same reasoning covers the host: posters printed before the move to
`hellomin.app` encode `api.kinapp.social/<location>/<design>`. That Worker
route is kept alive permanently, so those codes still count scans, and the
generator marks them legacy rather than broken. New codes must never be minted
on the old host.

Three files, each doing one thing:

| File | Job |
|---|---|
| `assets/js/qr-encode.js` | The encoder. Byte mode, versions 1–10, all four error-correction levels. No dependencies — nothing on a printed poster should depend on a script somebody else can change. |
| `assets/js/qr-style.js` | Turns the boolean grid into an SVG in Min's material: warm ink, pebble modules, softened finder corners, the wordmark on a resin badge. |
| `assets/js/qrgenerator.js` | The page. Controls, the 24-code contact sheet, and export as SVG, PNG or a ZIP of the whole run. |

Exports are **self-contained**: the wordmark is inlined as vector, there are
no linked images and no webfonts, so an SVG opens the same in Illustrator as
in a browser — and the PNG rasteriser is allowed to touch a canvas at all
only because of that.

### Things that were tried and rejected

Both of these were built, measured against a real decoder, and taken back
out. They are recorded here so nobody re-adds them:

- **A caption inside the code's own sheet.** Small dense type produces false
  finder-pattern candidates; a decoder that read the code at every size
  stopped reading it once the URL was set underneath. Labels now sit *beside*
  the artwork — in the contact sheet's HTML, and in the filename for
  downloads.
- **Separated dot modules.** Gaps break the timing pattern's alternating run.
  It failed at every dot size tried, including dots big enough to touch.
  Pebble modules already round every free corner, so a lone module still
  comes out as a circle — the look survives without the gaps.

Two more constraints worth knowing before changing the styling: the violet
gradient is deliberately **dark at both ends** (the system's `--violet-deep`
measures 2.7:1 on cream, and a decoder's threshold lands in the middle of
that), and gradient element ids carry a hash of the code so two dozen of
these SVGs can share one document. A repeated id is what made the print
sheet lose every module while keeping its flat-filled eyes.

### Print notes

40 mm square is the smallest that scans comfortably at arm's length, and
that is exactly what the poster template reserves (`.poster__slot--qr` in
`assets/css/poster.css`). Keep the quiet zone — it is part of the artwork,
not a margin to trim. Warm ink on the resin ground is the print default; the
cave palette is inverted and belongs on screens.

## The Pro survey (`/survey/pro/`)

A feature-gating instrument, not a landing page. It answers one question:
**which extras are worth gating, and at what price.** `/survey/` asks where your
hours go; this one asks what you have paid to have a social life, and what a
paid Min would have to be. Sent to a recruited campus cohort, `noindex`, and
deliberately absent from `sitemap.xml` for the same reason as `/business/`.

Source instrument: `min-brain/Ideas/Inbox/2026-09-17 user willingness-to-pay
survey.md`. The model it feeds: `min-brain/Business/Money/business
model/consumer-subscription analysis.md`.

**The order is the design.** Six questions in two halves:

```
  1  what you have ALREADY paid for to have a social life
        ticks only, no amounts

  ── then, and only then ──

  2  the free product, described once   →  honest reaction
  3  what you'd use it for              →  intent
  4  which extras you'd want            →  tick all
  5  what YOUR ticks are worth          →  your number
  6  who answered
```

Three rules are enforced in code, not in copy. A change to the page that breaks
one of them costs more than it looks:

- **Explain the free product first, price last.** Nothing is priced until the
  person has read what the free version does and said what they would use it
  for. Move question 5 up and it prices a blank.
- **Every extra is a tick, never a rating.** The gating question is "who wants
  this", and a tick answers it. A five-point scale comes back four out of five
  for everything and ranks nothing.
- **We name no figure.** Question 5 lists that person's own question 4 ticks
  back to them and asks what *that* is worth. There is no euro amount anywhere
  in the markup, and that is on purpose.

**⚠️ Nothing on this page mentions AI, and nothing should.** An earlier draft
asked what people did when they hit a free AI usage limit; it was cut on
2026-09-18 because the association is not one Min wants. Min is a character, not
a chatbot, and the copy has to keep reading that way.

**Consequence for the analysis, worth knowing before anyone reads results:**
every respondent prices a different bundle, so there is no single average to
quote. The output is a cross-tab of extras against price. Someone who ticked
four extras and said €6 contributes €6 to all four. See the admin section of the
spec below, which spells out how that can be misread.

Two rows in question 4 are not what they appear to be, and both are noted in the
markup so they survive an edit:

| Row | What it really is |
| --- | --- |
| **Choose who you meet** | Read **split by gender**. It is a safety feature to one half of the cohort and a filtering feature to the other, and that split is the largest single risk in the subscription model. It is the only reason question 6 asks gender, and the page says so where it asks. |
| **Pick when / Pick where** | The other two variables an encounter has, beside "who". They are separate rows so the open question in min-brain's *chance vs control as the pro line* note is readable: ticked only together the tier is planning, ticked apart it is control and they can be gated apart. |
| **Works in other cities** | A **control**. Nobody who has not used the app can know whether another city is worth anything, so ticks measure the appeal of the sentence, not of the feature. A high count is not a reason to build it sooner. |

**The lists live in two files.** `SERVICES`, `INTENTS` and `EXTRAS` in
`assets/js/pro-survey.js` must stay in step with `SERVICE_KEYS`, `INTENT_KEYS`
and `EXTRA_KEYS` in the Worker, the same rule the poster lists already follow.
Anything the Worker does not recognise is dropped on the way in, so a row added
on one side only is a box people can tick that records nothing. Note that
`language` and `dating` appear in two different lists meaning different things,
so each array validates against its own allowlist.

**Backend:** `POST api.hellomin.app/pricing`, which does not exist yet. The full
handover spec — payload, allowlists, validation, D1 schema, the three admin
queries, and the two things the endpoint must never do — is
`outputs/pricing-endpoint-spec-2026-09-17.md`. Until it lands the page submits
and shows an error.

## Local preview

```bash
python3 -m http.server 8000      # from the repo root
# open http://localhost:8000
```

For the waitlist form to submit locally, run the Worker and point the form at
it (see the `min-waitlist-worker` repo): set `window.KIN_API_BASE` before
`waitlist-hero.js` loads.

## The landing A/B (`/` and `/waitlist/`)

Two pages, and deliberately not two versions of one page:

| | |
| --- | --- |
| `/` — **side A** | The homepage. Long-form landing, hero headline finishing on a word that keeps changing ("say hello to your neighbour / a campus crush / …"), everything below the fold |
| `/waitlist/` — **side B** | The waitlist page. Three-slide banner, one field, the whole thing above the fold |

Which one a visitor sees is decided **per QR scan, in the Worker**, and written
on the row that counts the scan — see `handleScan` and `VARIANT_PATHS` in
`min-waitlist-worker src/index.js`.

Neither page splits anything itself, and neither ever bounces. Type the address
in and you get the homepage; follow a link to `/waitlist/` and you get that.
Only a poster scan is split.

`/ads/` is **outside this test** — it declares no `data-variant` and its
signups carry `variant = NULL`. Adding a third landing page to a two-sided
test would not make it a three-sided test; it would make the two sides
incomparable, because only one of them would be carrying paid traffic.

Each page declares its own side as `<html data-variant="a">`, which
`assets/js/scan-attribution.js` reads and sends with every signup off that
page, scanned or not. The attribute rather than the path: the path differs
between the live site, a local file server and a copy opened from disk, and a
variant that is wrong in one of those is wrong silently.

`scan-attribution.js` also reports the **arrival** — it posts the scan's token
to `POST /scan/land` so the Worker can stamp that the page actually rendered.
A scan is a camera pointed at paper and an arrival is a page that drew; the gap
between them is scans that never made it, and without it every conversion rate
is measured against the larger number. It fires on import rather than from a
call in each page, so a page cannot forget it and read as somewhere nobody
reaches.

**Nothing is written to the device.** No cookie, no `localStorage`, no
`sessionStorage`, so there is still no consent banner. The reload guard the
arrival ping would normally want lives in the Worker instead, as
`WHERE landed_at IS NULL`.

### The letters moved on 2026-09-16

This test used to be two homepages: a static-headline control at `/`, and the
changing-headline page at `/b/`. The control is deleted, the changing-headline
page took its place as `/`, and `/waitlist/` became the other side.

So `a` and `b` name different pages either side of that date. The old variant
data was cleared rather than summed with the new — see
`min-waitlist-worker migrations/0008_variant_letters_moved.sql`. The poster
A/B kept every row of its history; only the page label was cleared.

**The test ended on 2026-10-09.** `LANDING_SPLIT = false` in
`min-waitlist-worker src/index.js` sends every scan to the homepage as side
`a`. `/waitlist/` still works, but declares no variant any more: `b` is `/b/`
now. Don't end a test by pointing both sides of `VARIANT_PATHS` at `/`:
that changes what `b` means and needs the variant data cleared.

### The headline test (from 2026-10-13)

`/b/` is a copy of the homepage with one change, the hero headline:

| | Headline |
| --- | --- |
| `/` — side A | spontaneous / **IRL meetings** / right around the corner |
| `/b/` — side B | a dose of / **social moment** / delivered across your street |

Everything else is the same, so the test measures the headline alone. Copy any
homepage edit into `b/index.html` too, or the two sides drift apart. On phones
`/b/` sets the headline a little smaller so its longer third line stays on one
line. That is the only style it adds.

To run it, in `min-waitlist-worker src/index.js`: set `VARIANT_PATHS.b` to
`'/b/'`, turn `LANDING_SPLIT` back on, and clear the old `b` variant data
first. Until 2026-10-09 `b` meant `/waitlist/`.

### Side C: the emotional hero (draft, from 2026-11-02)

`/c/` is the homepage with the hero swapped: "stop wasting your life / on
screens. / **go do something.**" and "min is here to make it *easier*." on the
left, and where the homepage has its phone, a coverflow of min's offer cards.
The card is the Figma one (min-app › 11 Offer card, node 2730:969), built as
`.acard` in `assets/css/activity-card.css`. `assets/css/offer-flow.css` places
the cards and `assets/js/offer-flow.js` steps them: auto-advance while visible
(never with reduced motion), plus swipe, arrow keys, a tap on a side card, or
the dots. It needs four cards or more.

The four offers (coffee, board games, bouldering, a solo museum hour) are
written in the page. Their photos are AI-generated in Figma (frames 2740:356–359
on the Offer card page) and live in `assets/img/offers/` with the avatars and
tag shapes from the file; the venues are made up, so no real business is shown. It declares
`data-variant="c"` and is `noindex`.

Its copy below the fold is rewritten for the current idea (IRL activity on
demand, from the 2026-10-31 business plan): how it works is "see what's on
nearby / join one, or ask min / prepay and go", plus new facts and FAQ. The
homepage still describes the older one-to-one intro, so A against C compares
the whole page, not just the hero. The phone in "how it works" shows CSS
placeholder screens for steps 1 and 3 (the `.poffer` cards in the page's
`<style>`) until the real app screens are exported.

Not live yet. The Worker only accepts `a` and `b` (`VARIANTS` in
`min-waitlist-worker src/index.js`), so a `/c/` signup is stored with no
variant until `'c'` is added there, along with `VARIANT_PATHS.c = '/c/'`.

## Backend

The waitlist API (validation, D1 storage, rate limiting, and other security
measures) is a Cloudflare Worker, and it lives in its own private repo:
**`the-kin-app/min-waitlist-worker`**. It used to be the `worker/` directory
here, and moved out on 2026-09-03 — this repo is public and GitHub Pages
serves every file in it, so the API source was on the open web at
`hellomin.app/worker/src/index.js`. Its README is the reference for the
endpoints, the D1 schema and the admin API.
