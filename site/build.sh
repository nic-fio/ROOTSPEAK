#!/usr/bin/env bash
# Copyright (c) 2026 Nicola Fiorillo
# SPDX-License-Identifier: GPL-2.0-or-later
# build.sh - builds the website of RootSpeak in site/public/. GitHub Actions
# (.github/workflows/site.yml) runs it and publishes the result on GitHub
# Pages, https://nic-fio.github.io/ROOTSPEAK/, at every push that changes the
# site, the manuals, the licences or the version.
#
# The site: the landing page (site/landing/index.html), the two manuals
# (self-contained) and the licence as a page. The downloads are the files of
# the GitHub release vVERSION, made by tools/release.sh: the landing page links
# them there.
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$ROOT/site/public
VERSION=$(sed -n 's/^#define RSPEAK_VERSION "\(.*\)"/\1/p' "$ROOT/src/common.h")
URL=https://nic-fio.github.io/ROOTSPEAK
ARCHIVE=rootspeak-$VERSION-linux-x86_64.tar.gz
FILES=("$ARCHIVE" "rootspeak_$VERSION-1_amd64.deb" "rootspeak-$VERSION-1.x86_64.rpm" "rootspeak-$VERSION-1-x86_64.pkg.tar.zst"
	"rootspeak-$VERSION-source.tar.gz")
RELEASE=https://github.com/nic-fio/ROOTSPEAK/releases/download/v$VERSION

for f in "${FILES[@]}" SHA256SUMS; do
	# the landing page names the version and the files: they must be the current ones
	grep -qF "$RELEASE/$f" "$ROOT/site/landing/index.html" ||
		{ echo "site/landing/index.html does not link $RELEASE/$f" >&2; exit 1; }
done

rm -rf "$OUT"
mkdir -p "$OUT"

cp "$ROOT/site/landing/index.html" "$OUT/index.html"
cp "$ROOT/docs/User Manual.html" "$ROOT/docs/Technical Manual.html" "$OUT/"
python3 "$ROOT/site/licence-page.py" "$ROOT/LICENSE.md" > "$OUT/licence.html"
# the earlier licences, linked from licence.html: their versions may still be
# used under them, at the user's choice
mkdir -p "$OUT/licences"
cp "$ROOT/LICENSE-PolyForm-Noncommercial-1.0.0" "$OUT/licences/LICENSE-PolyForm-Noncommercial-1.0.0.txt"
cp "$ROOT/LICENSE-0.2.1" "$OUT/licences/LICENSE-0.2.1.txt"
cp "$ROOT/LICENSE-0.2.0" "$OUT/licences/LICENSE-0.2.0.txt"

# canonical URL, link preview and a search-friendly title for each page
SEO=$ROOT/site/seo-head.py
python3 "$SEO" "$OUT/User Manual.html" "$URL/User%20Manual.html" \
    "RootSpeak User Manual — messages to Linux users with read confirmation" \
    "How to use RootSpeak: install it, send messages to the users of a Linux machine, follow who confirmed, remind, revoke, the full-screen interface and every command."
python3 "$SEO" "$OUT/Technical Manual.html" "$URL/Technical%20Manual.html" \
    "RootSpeak Technical Manual — architecture, message store and security" \
    "How RootSpeak works: the message store, delivery to terminals and desktops, confirmations, security, the specification and how it is tested on 22 distributions."
python3 "$SEO" "$OUT/licence.html" "$URL/licence.html" \
    "RootSpeak licence: GPL-2.0-or-later" \
    "RootSpeak is free software, under the GNU General Public License, version 2 or any later version; the source code is public."

cp "$ROOT/site/og.jpg" "$OUT/og.jpg"
cp "$ROOT"/site/google*.html "$OUT/" 2>/dev/null || true
TODAY=$(date +%F)
{
    echo '<?xml version="1.0" encoding="UTF-8"?>'
    echo '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    for p in "" "User%20Manual.html" "Technical%20Manual.html" "licence.html"; do
        echo "  <url><loc>$URL/$p</loc><lastmod>$TODAY</lastmod></url>"
    done
    echo '</urlset>'
} > "$OUT/sitemap.xml"

echo "built $OUT (version $VERSION):"
(cd "$OUT" && find . -type f -printf '  %p  %s bytes\n' | sort)
