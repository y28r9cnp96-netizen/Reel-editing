#!/bin/sh
# Downloads the brand fonts (Cairo + Inter, Google Fonts, OFL) into ./fonts with a local g.css.
set -e; mkdir -p fonts; cd fonts
curl -s -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36" \
  "https://fonts.googleapis.com/css2?family=Cairo:wght@500;700;800;900&family=Inter:wght@500;700;800;900&display=swap" -o g.css
for u in $(grep -oE "https://fonts.gstatic.com[^)]+" g.css | sort -u); do f=$(echo "$u" | md5sum | cut -c1-10).woff2; curl -s "$u" -o "$f"; sed -i "s#$u#$f#g" g.css; done
echo "fonts ready"
