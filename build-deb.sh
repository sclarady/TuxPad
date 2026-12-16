#!/bin/sh
# Build the TuxPad .deb from this repository.
# Usage: ./build-deb.sh      (needs dpkg-deb; no terminal skills needed beyond this)
set -e
cd "$(dirname "$0")"
VERSION=$(sed -n 's/^VERSION = "\(.*\)"/\1/p' src/tuxpad/version.py)
OUT="tuxpad_${VERSION}_all.deb"
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
install -d "$T/usr/share/icons/hicolor/scalable/apps" "$T/DEBIAN" "$T/usr/bin" "$T/usr/share/tuxpad" "$T/usr/share/applications" "$T/usr/share/doc/tuxpad"
install -m 644 packaging/debian/control "$T/DEBIAN/control"
install -m 755 packaging/tuxpad "$T/usr/bin/tuxpad"
install -m 644 src/tuxpad/*.py "$T/usr/share/tuxpad/"
install -m 644 packaging/tuxpad-logo.png TuxPad-User-Guide.pdf TuxPad-GPLv3-License.pdf "$T/usr/share/tuxpad/"
install -m 644 packaging/tuxpad.desktop "$T/usr/share/applications/tuxpad.desktop"
install -m 644 packaging/debian/copyright "$T/usr/share/doc/tuxpad/copyright"
for f in packaging/icons/tuxpad-*.png; do
  size=${f#packaging/icons/tuxpad-}; size=${size%.png}
  install -d "$T/usr/share/icons/hicolor/$size/apps"
  install -m 644 "$f" "$T/usr/share/icons/hicolor/$size/apps/tuxpad.png"
done
dpkg-deb --root-owner-group -Zxz --build "$T" "$OUT"
echo "Built $OUT"
