# Rebuilds /helsinki/ from the current homepage (index.html): same look,
# page-specific words. Run from the repo root after the homepage changes:
#   python3 scripts/build-helsinki.py .
# Edit the words in this file, not in the generated HTML.
import json, re, sys
root = sys.argv[1]
s = open(f"{root}/index.html").read()

def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (n, old[:90])
    s = s.replace(old, new)

def sub(pat, new, flags=re.S):
    global s
    s, n = re.subn(pat, new, s, count=1, flags=flags)
    assert n == 1, pat[:90]

URL = "https://hellomin.app/helsinki/"
T = "Things to do and people to meet in Helsinki, right now | min"
D = ("min offers a few things to do nearby in Helsinki, right now: a coffee, a board game night, a museum hour. "
     "Go alone or with people who share an interest. Tap once, prepay, and go. "
     "Launching for Helsinki-area students, exchange students included, in early 2027.")
OGD = "Free hour in Helsinki? Go do something. min offers a few real things to do nearby, right now, alone or with people."

# top comment + no A/B variant (this page sits outside the landing test)
sub(r'^<!DOCTYPE html>\n<!--.*?-->\n<html lang="en" data-variant="c">',
    '''<!DOCTYPE html>
<!-- NOT RELEASED YET: noindex, and nothing links here, until the manual
     translation is done. To release: drop the robots meta below, add the
     page to sitemap.xml and llms.txt, and link it from the homepage footer.

     Helsinki city landing page. A copy of the homepage (/) as of
     2026-12-07: same hero, offer cards, "takes effort" section, FAQ and
     closer, same CSS and JS. Only the words change, towards Helsinki and
     the searches in the AEO suggestions doc (min/aeo, 2026-11-23). When
     the homepage changes, rebuild this page from it rather than editing
     the two apart.

     No data-variant on <html>, on purpose: this page is outside the QR
     landing A/B, so its signups file as variant = NULL (same as /ads/)
     rather than counting for side a or b. -->
<html lang="en">''')

rep("<title>min — Something real to do nearby, right now</title>", f"<title>{T}</title>")
sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{D}">')
rep('<link rel="canonical" href="https://hellomin.app/">',
    f'<meta name="robots" content="noindex, follow">\n<link rel="canonical" href="{URL}">')
rep('<meta property="og:title" content="min — Something real to do nearby, right now">', f'<meta property="og:title" content="{T}">')
sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{OGD}">')
rep('<meta property="og:url" content="https://hellomin.app/">', f'<meta property="og:url" content="{URL}">')

faq = [
 ("When does min launch in Helsinki?",
  "min launches first for students in the Helsinki area in early 2027. Join the waitlist and we'll email you when it opens."),
 ("Which schools does the student launch cover?",
  "All students in the Helsinki area: Aalto University, Arcada, Diak, Haaga-Helia, Hanken, Humak, Laurea, Metropolia, Uniarts, the University of Helsinki and more."),
 ("I'm an exchange student and don't know anyone. Can min help?",
  "Yes. min suggests small activities nearby in English, like a board game night with three other students, so you meet people around something to do instead of at a loud party."),
 ("What can I do alone in Helsinki?",
  "min has solo activities too: a quiet museum hour, a café with a book, a bouldering drop-in. Solo activities start straight away, with no waiting for a group."),
 ("Is there an app that just tells me what to do, without group chats?",
  "Yes, that's what min is for. Time, place, company and payment come with the offer, so there's nothing to coordinate."),
 ("Is min a dating app?",
  "No. min finds you something to do nearby, alone or with people who share an interest. The activity is the point. What happens after it is up to you."),
 ("How is min different from Meetup or event apps?",
  "Events are planned days or weeks ahead. min is for the free hour you have right now: live offers close by that you can go to straight away, with the time, place and payment already sorted in one tap."),
 ("Does it cost money?",
  "Using min is free, with no subscription. When you join an activity you prepay its item, like the coffee or the museum ticket, plus a small service fee. You see the full price before you accept, and if a group doesn't fill in time you get your money back."),
 ("What does min know about me?",
  "What you tell it in short chats and which activities you go to, so the offers fit you better. You can see, correct or delete it at any time. We don't sell your data, and min is built for GDPR from day one."),
 ("Is it safe?",
  "Activities happen in public venues, never anyone's home. min is 18+, with your date of birth confirmed at signup. Others only see a nickname, avatar, short intro and age range. You can cancel up to the meeting with a neutral “plans changed”, and block or report in one tap. Every report is reviewed by a person within 24 hours."),
]

graph = {"@context": "https://schema.org", "@graph": [
  {"@type": "WebPage", "@id": URL + "#page", "url": URL, "name": T, "description": D, "inLanguage": "en",
   "isPartOf": {"@id": "https://hellomin.app/#website"}, "about": {"@id": "https://hellomin.app/#app"},
   "publisher": {"@id": "https://hellomin.app/#organization"},
   "spatialCoverage": {"@type": "City", "name": "Helsinki", "containedInPlace": {"@type": "Country", "name": "Finland"}},
   "breadcrumb": {"@id": URL + "#breadcrumb"}},
  {"@type": "BreadcrumbList", "@id": URL + "#breadcrumb", "itemListElement": [
    {"@type": "ListItem", "position": 1, "name": "min", "item": "https://hellomin.app/"},
    {"@type": "ListItem", "position": 2, "name": "Helsinki", "item": URL}]},
  {"@type": "FAQPage", "@id": URL + "#faq", "mainEntity": [
    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
]}
ld = json.dumps(graph, ensure_ascii=False, indent=2)
sub(r'<script type="application/ld\+json">\n.*?\n</script>',
    lambda m: '''<!-- Same @ids as the homepage graph, so search engines read this as one
     more page of the same organisation and site, not a second min. Every
     answer below is word for word what the visible FAQ says. -->
<script type="application/ld+json">
''' + ld + "\n</script>")
# the A/B note in <head> belongs to the homepage
sub(r'\n<!-- ── The landing A/B ─.*?-->\n', "\n")

# hero: the city goes in the headline
sub(r'      <!-- The variant\'s whole idea:.*?</h1>',
    '''      <!-- The homepage's "go do something." push, with the city in the
           first two lines: the word this page exists to rank for. -->
      <h1 class="rise" data-delay="2">
        <span class="hero__line cry-soft">free hour</span>
        <span class="hero__line cry-soft">in Helsinki?</span>
        <span class="hero__line hero__line--lit">go do something.</span>
      </h1>''')
rep("We'll email you the moment min opens in your neighbourhood", "We'll email you the moment min opens in Helsinki", count=2)
rep('Launching for <b>all Helsinki students</b> first.', 'Launching for <b>all Helsinki-area students</b> first.')

# FAQ
rep('<h2 class="rise">Questions people ask</h2>', '<h2 class="rise">Questions people in Helsinki ask</h2>')
html = "\n".join(
  f'''          <details class="faq__item resin rise" data-delay="{min(1 + i // 3, 4)}">
            <summary>{q.replace("&", "&amp;")}<i aria-hidden="true"></i></summary>
            <div class="faq__answer"><p>
              {a.replace("&", "&amp;")}
            </p></div>
          </details>''' for i, (q, a) in enumerate(faq))
sub(r'(<div class="faq__list">\n).*?(\n        </div>\n      </div>\n    </section>)',
    lambda m: m.group(1) + html + m.group(2))

# closer
rep('<h2 class="rise">min is coming to Helsinki first</h2>', '<h2 class="rise">min starts in Helsinki</h2>')
sub(r'(<h2 class="rise">min starts in Helsinki</h2>\n        <p class="lede rise" data-delay="2">\n).*?(\n        </p>)',
    lambda m: m.group(1) + '''          From Otaniemi to Kumpula, Viikki to the city centre: min opens first for
          students in the Helsinki area in early 2027. Be one of the first to
          swap a scroll for something real.''' + m.group(2))

# footer: a way back to the homepage
rep('''      <a href="/privacy/">Privacy Policy</a> ·
      <a href="/waitlist/">Waitlist</a>''', '''      <a href="/">Home</a> ·
      <a href="/privacy/">Privacy Policy</a> ·
      <a href="/waitlist/">Waitlist</a>''')

open(f"{root}/helsinki/index.html", "w").write(s)
print("ok")
