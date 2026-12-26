/* ============================================================
   min — where this visit came from, and whether it arrived
   ------------------------------------------------------------
   One module owns the query-string contract the Worker redirects
   through, because two copies of it would drift and the drift
   would look like a result rather than a bug.

   Printed artwork's QR points at the Worker, never at the site:

     api.hellomin.app/<location>/<asset>/<design>
        │  counts the scan, draws a side of the landing A/B,
        │  mints a token for this one scan
        ▼
     hellomin.app/?l=kumpula&a=poster&p=unclesam&v=a&s=<token>
     hellomin.app/waitlist/?l=kumpula&a=card&p=happy&v=b&s=<token>

   Five values arrive:
     l  where the artwork was
     p  which design
     a  what it was printed on — poster or card (added 2026-09-22).
        A poster is walked past by hundreds and a card is handed to one
        person, so the same design converts at rates that have no
        meaningful average; the Worker keys every count on the pair.
        Always sent, including for a code printed before the asset layer,
        where the Worker resolves the short two-segment URL and says
        'poster' outright rather than leaving it to be guessed here.
     v  which of the two landing pages the Worker sent this scan to —
        a is the homepage, b is /waitlist/ (changed 2026-09-16; the
        letters named two homepages before that)
     s  this scan's token — the handle that ties scan, arrival
        and signup into one funnel

   Links we post ourselves (the Instagram bio, stories, ads) carry the
   usual campaign tags instead, and are read here too (added 2026-12-26):

     hellomin.app/?utm_source=instagram&utm_medium=paid
                  &utm_campaign=<campaign>&utm_content=<creative>

   See CAMPAIGN LINKS below.

   Codes already on walls point at api.kinapp.social, the OLD host,
   kept alive permanently because printed paper cannot be reissued.
   Both hosts run this same Worker and redirect here identically.

   Read once into memory and held for this page view only. NOTHING
   IS WRITTEN TO THE DEVICE — no cookie, no localStorage, no
   sessionStorage — which is what keeps the site clear of a consent
   banner, and it is deliberate rather than incidental.

   An earlier draft of the arrival ping kept a sessionStorage key to
   avoid pinging twice on a reload. It came out: the Worker already
   ignores a second ping (it only stamps where landed_at IS NULL),
   so the key bought one saved request and cost the one property on
   this page worth protecting. A dedup key written for analytics is
   not "strictly necessary" under ePrivacy, and it is not worth
   arguing about to save a 204.
   ============================================================ */

/* The Worker's origin. Lives here rather than in waitlist-form.js because
   this module is now the one place that knows how the site talks to the
   Worker — the form imports it. Override at deploy time by setting
   window.KIN_API_BASE before any module runs. */
export const API_BASE = (window.KIN_API_BASE || 'https://api.hellomin.app').replace(/\/$/, '');

/* Shapes only. min-waitlist-worker src/index.js holds the authoritative
   vocabularies (DESIGNS, ASSETS, LOCATIONS, VARIANTS) and stores anything it
   does not recognise as NULL, so adding a design or an asset type stays an
   edit over there — plus assets/js/qrgenerator.js, which has to mint the
   code offline, and nothing here. */
const SLUG_RE = /^[a-z0-9-]{1,32}$/;
const TOKEN_RE = /^[0-9a-f]{16}$/;

const params = new URLSearchParams(window.location.search);
const readMatch = (key, re) => {
  const value = params.get(key);
  return value && re.test(value) ? value : null;
};

/* Which page this is, taken from <html data-variant>, not from the path.
   The attribute is declared in the markup of each homepage, so it is right
   on the live site, right behind a local file server, and right in a copy
   opened from disk — all three of which give a different location.pathname.

   Falls back to ?v= when a page carries no attribute, and to null when
   neither is there. null is correct for a page outside the test —
   /partners/, /business/ — where forcing a side would file signups under a
   page nobody was shown. /waitlist/ IS in the test now and declares b for
   itself. */
const pageVariant = document.documentElement.dataset.variant || null;
const declared = pageVariant === 'a' || pageVariant === 'b' ? pageVariant : null;
const fromQuery = params.get('v');

export const attribution = {
  poster: readMatch('p', SLUG_RE),
  /* What that design was printed on. Not defaulted to 'poster' when it is
     missing: the Worker sends it on every scan including the legacy ones, so
     an absent ?a= means somebody hand-edited the address or the page was
     reached without a scan at all. Filling it in here would invent a poster
     the Worker never counted. The Worker applies its own default on the way
     in, where it can see whether a design came with it. */
  asset: readMatch('a', SLUG_RE),
  location: readMatch('l', SLUG_RE),
  /* The page wins over the query string. ?v= says which side the Worker
     drew; the attribute says which side actually rendered. They agree on a
     normal scan, and when they don't — someone editing the address bar, a
     stale link — what the person SAW is the honest answer. */
  variant: declared || (fromQuery === 'a' || fromQuery === 'b' ? fromQuery : null),
  scanToken: readMatch('s', TOKEN_RE),
};

/* ---- the arrival ----------------------------------------------
   A scan is a camera pointed at paper. An arrival is a page that actually
   rendered. They have always been counted as one number and they are not one
   number: camera previews get dismissed, redirects get abandoned on the walk
   to the platform, phones lose signal mid-hop. Every rate measured against
   scans alone was measured against the larger of the two.

   This runs on import rather than on an explicit call from each page. A page
   that forgot the call would report zero arrivals and read as a page nobody
   reaches — a silent, plausible, wrong number. Importing the form imports
   this, and the ping is gated on a token no page has unless a scan sent it
   here, so the pages outside the test stay silent on their own.

   sendBeacon, not fetch: it survives the page being closed a second later,
   it needs no preflight, and there is nothing to wait for — the Worker
   answers 204 and the page has no use for it. */
function reportArrival() {
  const token = attribution.scanToken;
  if (!token) return false;

  /* No dedup guard here on purpose — see the note at the top. A reload sends
     a second ping and the Worker ignores it: the UPDATE only matches where
     landed_at IS NULL, so the arrival keeps its original timestamp and the
     count cannot be inflated by anyone hammering refresh. */
  return beacon('/scan/land', { s: token });
}

/* A function declaration, so it is hoisted for reportArrival's call below. */
function beacon(path, data) {
  const url = API_BASE + path;
  const body = JSON.stringify(data);

  try {
    /* text/plain keeps it a simple request: no OPTIONS, no round trip before
       the one that matters. The Worker parses the body as JSON regardless. */
    if (navigator.sendBeacon) {
      const ok = navigator.sendBeacon(url, new Blob([body], { type: 'text/plain;charset=UTF-8' }));
      if (ok) return true;
      /* sendBeacon returns false when the browser refuses to queue it — over
         its size budget, or blocked. Fall through to fetch rather than losing
         the arrival. */
    }
    fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'text/plain;charset=UTF-8' },
      body: body,
      keepalive: true,
      mode: 'cors',
      credentials: 'omit',
    }).catch(() => { /* an unreported arrival costs one row of analytics */ });
    return true;
  } catch (e) {
    return false;
  }
}

export const arrived = reportArrival();

/* ---- CAMPAIGN LINKS --------------------------------------------
   The same idea as a poster scan, for links people tap: which link brought
   this visit, how many visits it brought, and how many of those signed up.

   The tags say which link was tapped. They are the same for everyone who taps
   it, so they identify nobody, and like everything above they are read from
   the address and never written to the device. */
const UTM_KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'];
const UTM_RE = /^[a-z0-9._-]{1,64}$/;

/* Ad links are typed by hand into Meta's boost screen, so forgive case and
   spaces: "January Poster" is stored as january-poster. Anything else outside
   the shape is dropped. The Worker checks the shape again. */
const readTag = (key) => {
  const value = (params.get(key) || '').trim().toLowerCase().replace(/\s+/g, '-');
  return UTM_RE.test(value) ? value : null;
};

const tags = {};
for (const key of UTM_KEYS) {
  const value = readTag(key);
  if (value) tags[key] = value;
}

/* Instagram and Facebook add ?fbclid=<id> to links tapped inside them, ads and
   ordinary posts alike. The id is Meta's and could be matched to a person, so
   it is never sent anywhere: only whether one was there, which still says
   "from Instagram or Facebook" when a link went out without tags. */
const fromMeta = params.has('fbclid');

/* null when the visit carried neither, so that an untagged signup posts the
   exact body it always has. */
export const campaign = Object.keys(tags).length || fromMeta
  ? { ...tags, fbclid_present: fromMeta }
  : null;

/* One visit, one count. A poster scan has a token the Worker can use to ignore
   repeats; a link has nothing of the kind, so repeats are left out here:
   reloads and the back button by the navigation type, and a second page of
   ours by the referrer, since the tags are carried along to it below. */
function isFirstPage() {
  const nav = performance.getEntriesByType ? performance.getEntriesByType('navigation')[0] : null;
  if (nav && nav.type !== 'navigate') return false;
  return !document.referrer.startsWith(window.location.origin + '/');
}

function reportCampaignVisit() {
  if (!campaign || !isFirstPage()) return false;
  return beacon('/utm/land', {
    ...campaign,
    variant: attribution.variant,
    path: window.location.pathname,
  });
}

/* Nothing is stored, so the address is the only memory there is. Somebody who
   taps an ad, lands on the homepage and then follows "Waitlist" has to take
   the tags along or they sign up as "came from nowhere". fbclid goes along as
   a bare 1, not as Meta's id. */
const SIGNUP_PATHS = new Set(['/', '/waitlist/', '/ads/']);

function carryTags() {
  if (!campaign) return;
  document.querySelectorAll('a[href]').forEach((a) => {
    /* "#hero-email" is a jump on this page, not a way off it. */
    if (a.getAttribute('href').startsWith('#')) return;
    const url = new URL(a.href, window.location.href);
    if (url.origin !== window.location.origin || !SIGNUP_PATHS.has(url.pathname)) return;
    for (const [key, value] of Object.entries(tags)) url.searchParams.set(key, value);
    if (fromMeta) url.searchParams.set('fbclid', '1');
    a.href = url.pathname + url.search + url.hash;
  });
}

/* A counter must never be the reason a page or its form stops working. */
try { reportCampaignVisit(); carryTags(); } catch (e) { /* one visit uncounted */ }
