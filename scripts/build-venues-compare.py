# Rebuilds /venues/ and /compare/ from the current homepage (index.html): same look,
# page-specific words. Run from the repo root after the homepage changes:
#   python3 scripts/build-venues-compare.py .
# Edit the words in this file, not in the generated HTML.
"""Build /venues/ and /compare/ from the current homepage (/index.html):
same head CSS, nook hero with the offer-card coverflow, night room,
FAQ pebbles, closer, footer and dock. Only the words and the middle
sections change."""
import json, re, sys, html as H
root = sys.argv[1]
HOME = open(f"{root}/index.html").read()

def esc(t): return H.escape(t, quote=False)

def build(*, path, comment, title, desc, og_desc, h1, sub, actions, fineprint,
          sections, faq, faq_h2, closer_h2, closer_lede, closer_actions, closer_fine,
          dock, scripts, extra_css="", graph_extra=(), faq_lede=None, hero_cards=True):
    s = HOME
    def rep(old, new, count=1):
        nonlocal s
        n = s.count(old); assert n == count, (path, n, old[:90]); s = s.replace(old, new)
    def sub_(pat, new):
        nonlocal s
        s, n = re.subn(pat, new, s, count=1, flags=re.S); assert n == 1, (path, pat[:90])
    url = f"https://hellomin.app/{path}/"

    sub_(r'^<!DOCTYPE html>\n<!--.*?-->\n<html lang="en" data-variant="c">',
         lambda m: f'''<!DOCTYPE html>
<!-- {comment}

     Built from the homepage (/) as of 2026-12-07: same CSS, nook hero
     with the offer cards, night room, FAQ and closer. Only the words and
     the middle sections change. When the homepage's look changes,
     rebuild this page from it rather than editing the two apart.

     No data-variant on <html>: outside the QR landing A/B. The FAQPage
     JSON-LD below is word for word the visible FAQ. -->
<html lang="en">''')
    rep("<title>min — Something real to do nearby, right now</title>", f"<title>{esc(title)}</title>")
    sub_(r'<meta name="description" content="[^"]*">', lambda m: f'<meta name="description" content="{H.escape(desc)}">')
    rep('<link rel="canonical" href="https://hellomin.app/">',
        f'<meta name="robots" content="noindex, follow">\n<link rel="canonical" href="{url}">')
    rep('<meta property="og:title" content="min — Something real to do nearby, right now">', f'<meta property="og:title" content="{H.escape(title)}">')
    sub_(r'<meta property="og:description" content="[^"]*">', lambda m: f'<meta property="og:description" content="{H.escape(og_desc)}">')
    rep('<meta property="og:url" content="https://hellomin.app/">', f'<meta property="og:url" content="{url}">')

    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + "#page", "url": url, "name": title, "description": desc, "inLanguage": "en",
         "isPartOf": {"@id": "https://hellomin.app/#website"}, "about": {"@id": "https://hellomin.app/#app"},
         "publisher": {"@id": "https://hellomin.app/#organization"}},
        *graph_extra,
        {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]}
    sub_(r'<script type="application/ld\+json">\n.*?\n</script>',
         lambda m: '<script type="application/ld+json">\n' + json.dumps(graph, ensure_ascii=False, indent=2) + "\n</script>")
    sub_(r'\n<!-- ── The landing A/B ─.*?-->\n', "\n")
    if extra_css:
        rep("</style>\n\n<script>\n/* One screen", extra_css + "\n</style>\n\n<script>\n/* One screen")

    # hero words + actions
    sub_(r"      <!-- The variant's whole idea:.*?</h1>\n      <p class=\"lede cry-sub rise\" data-delay=\"3\">.*?</p>",
         lambda m: '      <h1 class="rise" data-delay="2">\n' + "\n".join(
             f'        <span class="hero__line {"hero__line--lit" if i == 2 else "cry-soft"}">{l}</span>' for i, l in enumerate(h1))
         + f'\n      </h1>\n      <p class="lede cry-sub rise" data-delay="3">{sub}</p>')
    if actions is not None:
        sub_(r'      <!-- The signup itself.*?(\n      <p class="fineprint)', lambda m: actions + m.group(1))
    if not hero_cards:
        sub_(r"\n      <!-- min's live offers.*?<div class=\"wmin min-wave\"[^>]*></div>\n      </div>\n", "\n")
    sub_(r'<p class="fineprint rise" data-delay="5">.*?</p>', lambda m: f'<p class="fineprint rise" data-delay="5">{fineprint}</p>')

    # the middle: everything from the effort section up to the FAQ
    sub_(r'    <!-- ── effort → min ─.*?(    <!-- ── questions ─)', lambda m: sections + "\n" + m.group(1))

    # FAQ
    rep('<h2 class="rise">Questions people ask</h2>', f'<h2 class="rise">{esc(faq_h2)}</h2>')
    if faq_lede:
        rep("If we've missed yours, reply to the waitlist email — a person answers it.", faq_lede)
    items = "\n".join(f'''          <details class="faq__item resin rise" data-delay="{min(1 + i // 2, 4)}">
            <summary>{esc(q)}<i aria-hidden="true"></i></summary>
            <div class="faq__answer"><p>
              {esc(a)}
            </p></div>
          </details>''' for i, (q, a) in enumerate(faq))
    sub_(r'(<div class="faq__list">\n).*?(\n        </div>\n      </div>\n    </section>)', lambda m: m.group(1) + items + m.group(2))

    # closer
    rep('<h2 class="rise">min is coming to Helsinki first</h2>', f'<h2 class="rise">{closer_h2}</h2>')
    sub_(r'(<section class="closer" id="closer">.*?<p class="lede rise" data-delay="2">\n).*?(\n        </p>)',
         lambda m: m.group(1) + "          " + closer_lede + m.group(2))
    if closer_actions is not None:
        sub_(r'(<section class="closer" id="closer">.*?)<div class="hero__actions rise" data-delay="3">.*?(\n      </div>\n    </section>)',
             lambda m: m.group(1) + closer_actions + m.group(2))
    if closer_fine:
        rep("\n      </div>\n    </section>\n  </div>\n\n</main>", f"\n        <p class=\"fineprint rise\" data-delay=\"4\">{closer_fine}</p>\n      </div>\n    </section>\n  </div>\n\n</main>")

    # footer, dock, scripts
    rep('''      <a href="/privacy/">Privacy Policy</a> ·
      <a href="/waitlist/">Waitlist</a>''', '''      <a href="/">Home</a> ·
      <a href="/privacy/">Privacy Policy</a> ·
      <a href="/waitlist/">Waitlist</a>''')
    if dock:
        href, label = dock
        rep('<a class="dock-cta btn btn--primary" href="#hero-email">', f'<a class="dock-cta btn btn--primary" href="{href}">')
        sub_(r'(<a class="dock-cta.*?<span class="btn__label">)Join waitlist(</span>)', lambda m: m.group(1) + label + m.group(2))
    sub_(r'<script type="module">\n  import \{ waitlistForms \}.*?</script>', lambda m: scripts)
    out = f"{root}/{path}/index.html"
    import os; os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(s)

ARROW = '''<svg class="btn__arrow" width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
                  <path d="M2 8h11M9 4l4 4-4 4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>'''
def button(href, label, indent="      "):
    return f'''{indent}<div class="hero__actions">
{indent}  <div class="signup-block rise" data-delay="4">
{indent}    <a class="btn btn--primary btn--lg" href="{href}">
{indent}      <span class="btn__fill" aria-hidden="true"></span>
{indent}      <span class="btn__flash" aria-hidden="true"></span>
{indent}      <span class="btn__label">{label}</span>
{indent}      {ARROW}
{indent}    </a>
{indent}  </div>
{indent}</div>'''

def wins(items):
    return '          <ul class="effort__wins">\n' + "\n".join(
        f'''            <li class="rise" data-delay="{i + 1}">
              <b>{esc(b)}</b>
              <span>{esc(t)}</span>
            </li>''' for i, (b, t) in enumerate(items)) + "\n          </ul>"

def facts(items):
    return '        <ul class="facts__grid">\n' + "\n".join(
        f'''          <li class="fact resin rise" data-delay="{i + 2}">
            <b>{esc(b)}</b>
            <p>{esc(t)}</p>
          </li>''' for i, (b, t) in enumerate(items)) + "\n        </ul>"

BASE_IMPORTS = '''  import {{ offerFlow }} from '/assets/js/offer-flow.js?v=20261105a';
  import {{ offerCountdowns }} from '/assets/js/offer-countdown.js?v=20261105b';
  import {{ minWave }} from '/assets/js/min-wave.js?v=20261104a';{extra}
  offerFlow();       // the hero's coverflow of offer cards
  offerCountdowns(); // the cards' 'starts in mm:ss' timers tick
  minWave();         // min in front of the cards: live eyes, reflection'''

# ═════ /venues/ ═════════════════════════════════════════════════════
MAIL = "mailto:hello@hellomin.app?subject=min%20for%20venues&amp;body=Our%20place%3A%0AWhere%20we%20are%3A%0AWhen%20we%27re%20quiet%3A%0A"
venues_faq = [
 ("What kind of guests does min bring?",
  "People nearby with a free hour: students, friends in small groups, and people looking to meet others around something to do. Many of them wouldn't have found your place otherwise."),
 ("Can I choose when guests come?",
  "Yes. You pick the times you want filled, whether that's a slow weekday afternoon or a new evening you're trying to build up."),
 ("Can I host my own events?",
  "Yes. Run a quiz, a tasting, a game night or a workshop, and min puts it in front of people nearby who'd enjoy it."),
 ("How is this different from Wolt or ResQ?",
  "Delivery apps send your food out the door, and leftover apps sell what's left at a discount. min brings people in: they sit down, stay a while and get to know your place."),
 ("Do I need to install anything?",
  "No. Guests pay in the min app, then come in and order like anyone else. Nothing changes behind your counter."),
 ("When does it start?",
  "min opens in Helsinki in early 2027. We're choosing the first venues now."),
]
venues_sections = f'''    <!-- ── what min brings ──────────────────────────────────── -->
    <section class="facts" id="how" data-reveal>
      <div class="shell">
        <h2 class="rise" style="max-width: 22ch">what min brings <span class="facts__scare">through your door</span></h2>
        <p class="lede section-lede rise" data-delay="1">
          Not a deal app, not a delivery app. Real people, in your place, when you want them.
        </p>
{facts([
 ("A new crowd", "Students and groups nearby who are looking for something to do, and may never have walked past your door."),
 ("At the times you choose", "Fill a slow afternoon, build up a new evening, or keep a regular night busy. You decide when."),
 ("Your own events, boosted", "Host a quiz, a tasting or a game night, and min puts it in front of people nearby who'd love it."),
 ("People back in your place", "Delivery sends your food out the door. min brings people in to sit down, stay a while and come back."),
])}
      </div>
    </section>

    <!-- ── how it works ─────────────────────────────────────── -->
    <section class="effort" id="steps" data-reveal>
      <div class="shell">
        <h2 class="effort__title rise">Three steps, and you <em class="effort__less">set the first</em></h2>
{wins([
 ("Set your offer or event", "A coffee and pulla, a table for a board game night, a tasting you're hosting. You choose what and when."),
 ("min shows it to people nearby", "People close by who are free and into that kind of thing see it, alone or as a small group."),
 ("They prepay and walk in", "Already paid before they arrive. They sit down, stay a while, and come back."),
])}
        <p class="effort__go rise" data-delay="4">All that's left is to put the kettle on.</p>
      </div>
    </section>

    <!-- ── cost: no number on purpose, this is marketing ────── -->
    <section class="effort" id="cost" data-reveal>
      <div class="shell">
        <h2 class="effort__help rise">Far <em class="effort__less">friendlier</em> than a delivery app</h2>
        <p class="lede section-lede rise" data-delay="1" style="margin: 24px auto 0">
          A small share of what guests prepay, and only when they walk in.
          No monthly fee, no setup cost, no exclusivity. If nobody comes, you pay nothing.
        </p>
      </div>
    </section>
'''
build(path="venues",
      comment="NOT RELEASED YET: noindex and not in sitemap.xml or llms.txt. Public venue page from the AEO suggestions doc (min/aeo/AEO suggestions 2026-11-23.md, section 2), for venue searches like \"how to get more customers\" or \"how to fill quiet hours\". To release: drop the robots meta, add the page to sitemap.xml and llms.txt, and link it from the homepage footer.",
      title="min for venues: new guests, groups and events, prepaid | min",
      desc="min brings students and groups nearby into cafés, bars and museums, at the times you choose, and boosts the events you host. Guests prepay before they walk in. People back in your place, not out the door with delivery. Helsinki, from early 2027.",
      og_desc="More people through your door, not out of it. Students, groups and your own events, prepaid.",
      h1=["more people", "through your door,", "not out of it."],
      sub="Students and groups nearby, <i>prepaid</i>, when you want them.",
      actions=button("#closer", "Talk to us"),
      fineprint="For <b>cafés, bars and museums</b> in Helsinki. From <b>Early 2027</b>.",
      sections=venues_sections, faq=venues_faq, faq_h2="Questions venues ask",
      faq_lede='If we\'ve missed yours, email <a href="mailto:hello@hellomin.app">hello@hellomin.app</a> — a person answers it.',
      extra_css="\n  /* links in the night room's small print read as ink, not browser blue */\n  .night .closer .fineprint a, .faq__head .lede a { color: inherit; text-decoration: underline; text-underline-offset: 3px; }\n  /* four cards: two by two, not three and one */\n  #how .facts__grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }\n  @media (max-width: 720px) { #how .facts__grid { grid-template-columns: minmax(0, 1fr); } }",
      closer_h2="Want to be one of the first places?",
      closer_lede="Tell us where you are and what you'd like to fill or host. If you're in the Helsinki area\n          we'll come by, buy something, and talk it through in person.",
      closer_actions="<div class=\"hero__actions rise\" data-delay=\"3\">\n" + button(MAIL, "hello@hellomin.app", "          ").replace('<div class="hero__actions">', '<div>', 1) + "\n        </div>",
      closer_fine='Or answer <a href="/business/">a few questions about your place</a>.',
      dock=("#closer", "Talk to us"),
      scripts="<script type=\"module\">\n" + BASE_IMPORTS.format(extra="") + "\n</script>")

# ═════ /compare/ ════════════════════════════════════════════════════
APPS = "Timeleft, 222, Nomadtable, Meetup, Luma and Eventbrite"
cols = ["When you go", "Who you're with", "Who plans it", "What you pay"]
rows = [
 ("min", "The same hour you open the app", "Just you, a friend, or a few people nearby who share an interest", "Already sorted: time, place and payment come with the offer", "The coffee or the ticket, plus a small fee"),
 ("Timeleft", "A set day, booked ahead", "A table of strangers", "Timeleft picks the restaurant and the group", "A ticket or a membership, plus your meal"),
 ("222", "A date you're invited to", "A curated group of strangers", "222 picks the experience and the group", "A per-event fee or a membership"),
 ("Nomadtable", "Whenever someone posts a plan", "Other travellers and nomads in town", "You and the group, in a chat", "Whatever you agree between you"),
 ("Meetup", "When the group's organiser schedules it, often weeks ahead", "Members of an interest group", "Group organisers", "Often free; some groups and events charge"),
 ("Luma", "When a host schedules it", "Everyone who RSVPs, often a big crowd", "The host", "Free or ticketed, set by the host"),
 ("Eventbrite", "Ticketed dates, often weeks ahead", "Everyone who bought a ticket", "The organiser", "The ticket, plus booking fees"),
]
thead = "".join(f'<th scope="col">{esc(c)}</th>' for c in cols)
tbody = "\n".join(
  '              <tr' + (' class="vs-min"' if r[0] == "min" else '') + f'><th scope="row">{esc(r[0])}</th>'
  + "".join(f'<td data-label="{H.escape(c)}">{esc(v)}</td>' for c, v in zip(cols, r[1:])) + '</tr>' for r in rows)
compare_faq = [
 ("What's the difference between min and Timeleft?",
  "Timeleft matches you with strangers for a dinner on a set day, booked ahead. min is for the free hour you have right now: a few things to do nearby that you can go to straight away, alone or with people."),
 ("What's the difference between min and 222?",
  "222 invites you to a curated group dinner or experience with strangers on a date it picks. min shows you things to do nearby right now, and you choose whether to go alone, with a friend, or with a few people who share an interest."),
 ("What's the difference between min and Nomadtable?",
  "Nomadtable helps travellers find each other and plan things together in a chat. min skips the planning: the time, place and payment come with the offer, so you tap once and go."),
 ("How is min different from Meetup, Luma or Eventbrite?",
  "Meetup, Luma and Eventbrite list events that organisers schedule, often weeks ahead, and many draw a big crowd. min is for the free hour you have right now: small, everyday things nearby, like a coffee or a museum hour, ready to go in one tap."),
 ("What's the best app to meet people in Helsinki?",
  "It depends on when you're free. For a planned dinner with a table of strangers, Timeleft or 222. For meeting other travellers, Nomadtable. For a community or a big event, Meetup, Luma or Eventbrite. For something real to do with a free hour right now, alone or with people nearby, min."),
 ("Is min a subscription?",
  "No. Using min is free. When you join an activity you prepay its item, like the coffee or the museum ticket, plus a small service fee."),
]
compare_css = '''
  /* ── /compare/: the side-by-side table, in a dark resin panel ── */
  .vs-panel { max-width: 1080px; margin: clamp(48px, 8vh, 80px) auto 0; padding: clamp(12px, 2vw, 24px); border-radius: var(--radius-2xl); text-align: left; overflow-x: auto; }
  .vs { width: 100%; border-collapse: collapse; font-size: 15.5px; line-height: 1.45; }
  .vs th, .vs td { text-align: left; vertical-align: top; padding: 14px 12px; border-bottom: 1px solid rgba(250, 247, 242, 0.1); }
  .vs thead th { font-size: 13px; font-weight: var(--font-weight-semibold); letter-spacing: 0.04em; text-transform: uppercase; color: color-mix(in srgb, var(--ink) 60%, transparent); }
  .vs tbody th { font-weight: var(--font-weight-bold); white-space: nowrap; }
  .vs td { color: color-mix(in srgb, var(--ink) 80%, transparent); }
  .vs .vs-min th, .vs .vs-min td { color: var(--night-amber); font-weight: var(--font-weight-semibold); }
  .vs tr:last-child th, .vs tr:last-child td { border-bottom: 0; }
  /* compact hero: the answer, not a showcase. One column, no cards, the table right after. */
  .hero.hero--cry { min-height: 0 !important; height: auto !important; padding-block: clamp(72px, 12vh, 120px) clamp(56px, 9vh, 96px); }
  .hero--app.hero--cry .shell { grid-template-columns: minmax(0, 1fr) !important; max-width: 760px; }
  .hero--app.hero--cry .lede.cry-sub { max-width: 52ch; }
  .hero--cry .scroll-cta { display: none; }
  /* four 'fits better' cards: two by two, not three and one */
  #fit .facts__grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  @media (max-width: 720px) { #fit .facts__grid { grid-template-columns: minmax(0, 1fr); } }
  @media (max-width: 760px) {
    .vs, .vs tbody, .vs tr, .vs th, .vs td { display: block; }
    .vs thead { display: none; }
    .vs tr { padding: 14px 4px; border-bottom: 1px solid rgba(250, 247, 242, 0.1); }
    .vs tr:last-child { border-bottom: 0; }
    .vs tbody th, .vs td { border: 0; padding: 3px 0; white-space: normal; }
    .vs tbody th { font-size: 1.1rem; padding-bottom: 6px; }
    .vs td::before { content: attr(data-label) ": "; font-weight: var(--font-weight-bold); color: color-mix(in srgb, var(--ink) 60%, transparent); }
    .vs .vs-min td::before { color: color-mix(in srgb, var(--night-amber) 70%, transparent); }
  }'''
compare_sections = f'''    <!-- ── the side-by-side ──────────────────────────────────
         DRAFT FACTS, checked on 2026-12-07 against each app's own site
         or App Store listing and press. Prices and city counts move, so
         the table names none. Re-check before release. -->
    <section class="effort" id="how" data-reveal>
      <div class="shell">
        <h2 class="effort__title rise">Same idea, <em class="effort__less">different hour</em></h2>
        <p class="lede section-lede rise" data-delay="1" style="margin: 20px auto 0">Seven ways to meet people in Helsinki, side by side.</p>
        <div class="vs-panel resin rise" data-delay="2">
          <table class="vs">
            <thead><tr><th scope="col"><span class="visually-hidden">App</span></th>{thead}</tr></thead>
            <tbody>
{tbody}
            </tbody>
          </table>
        </div>
      </div>
    </section>

    <!-- ── where each fits ─────────────────────────────────── -->
    <section class="facts" id="fit" data-reveal>
      <div class="shell">
        <h2 class="rise" style="max-width: 22ch">where each one fits better</h2>
        <p class="lede section-lede rise" data-delay="1">
          Fair is fair. Each of these does something well. Here's when to pick which.
        </p>
{facts([
 ("Dinner with strangers", "If you want a planned dinner with a full table of new people, Timeleft and 222 are built for that."),
 ("Travelling", "New in town for a week? Nomadtable is made for finding other travellers and making plans together."),
 ("Communities and big events", "For a running club, a tech meetup or a concert, Meetup, Luma and Eventbrite list what's on."),
 ("A free hour, right now", "If you have an hour free now and want something real to do with it, alone or with a few people nearby, that's min."),
])}
      </div>
    </section>
'''
build(path="compare",
      comment=f"NOT RELEASED YET: noindex and not in sitemap.xml or llms.txt. Comparison page from the AEO suggestions doc (min/aeo/AEO suggestions 2026-11-23.md, section 3), widened to {APPS}. Publish after the beta starts, so min's row is live, not planned, and re-check the other rows first. To release: drop the robots meta, add the page to sitemap.xml and llms.txt, and link it from the homepage footer.",
      title=f"Meeting people in Helsinki: min vs {APPS} | min",
      desc="Ways to meet people in Helsinki, compared: Timeleft and 222 seat you with strangers on a set day, Meetup, Luma and Eventbrite list events weeks ahead, Nomadtable is for travellers planning together. min is for the free hour you have right now, alone or with people.",
      og_desc=f"Meeting people in Helsinki: min vs {APPS}, side by side.",
      h1=["meeting people", "in Helsinki?", "here's how the apps compare."],
      sub="Short answer: Timeleft and 222 plan dinners with strangers, Meetup, Luma and Eventbrite list events ahead, and Nomadtable is for travellers. min is for the free hour you have <i>right now</i>.",
      actions=button("#how", "See the side-by-side"), hero_cards=False,
      fineprint="min launches for <b>Helsinki-area students</b> in <b>Early 2027</b>.",
      sections=compare_sections, faq=compare_faq, faq_h2="Questions people ask when comparing",
      closer_h2="Free hour coming up?",
      closer_lede="min launches for students in the Helsinki area in early 2027. Join the\n          waitlist and be one of the first to swap a scroll for something real.",
      closer_actions=None, closer_fine=None, dock=None, extra_css=compare_css,
      scripts="<script type=\"module\">\n  import { waitlistForms } from '/assets/js/waitlist-form.js?v=20260922a';\n"
              + "\n  waitlistForms();   // hero + closer, the same module /waitlist posts through\n</script>")
print("ok")
