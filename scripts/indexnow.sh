#!/bin/sh
# Tell IndexNow search engines (Bing, and through it Copilot and ChatGPT
# search; also Yandex, Seznam, Naver) that pages on hellomin.app changed,
# so they re-crawl now instead of whenever they next pass by.
#
# Run it AFTER a change is live on hellomin.app (merged to main and
# GitHub Pages has finished building), not before: the engines fetch the
# pages straight away.
#
#   scripts/indexnow.sh                  # every URL in sitemap.xml + the AI files
#   scripts/indexnow.sh /helsinki/ /     # just these paths
#
# The key is the file at the site root, c6fa9e95f78bc2bc6853c0c15d813c3f.txt,
# whose contents are the key itself. Don't rename or delete it.
set -eu
cd "$(dirname "$0")/.."

HOST=hellomin.app
KEY=$(cat c6fa9e95f78bc2bc6853c0c15d813c3f.txt)

if [ "$#" -gt 0 ]; then
  URLS=$(for p in "$@"; do printf 'https://%s%s\n' "$HOST" "$p"; done)
else
  URLS=$( { sed -n 's:.*<loc>\(.*\)</loc>.*:\1:p' sitemap.xml
            printf 'https://%s/llms.txt\nhttps://%s/llms-full.txt\nhttps://%s/.well-known/brand-facts.json\n' "$HOST" "$HOST" "$HOST"; } )
fi

LIST=$(printf '%s\n' "$URLS" | sed 's/.*/"&"/' | paste -sd, -)
BODY=$(printf '{"host":"%s","key":"%s","keyLocation":"https://%s/%s.txt","urlList":[%s]}' "$HOST" "$KEY" "$HOST" "$KEY" "$LIST")

echo "Submitting:"; printf '  %s\n' $URLS
CODE=$(curl -s -o /dev/null -w '%{http_code}' -X POST https://api.indexnow.org/indexnow \
  -H 'Content-Type: application/json; charset=utf-8' --data "$BODY")
echo "IndexNow answered HTTP $CODE (200 or 202 = accepted)"
