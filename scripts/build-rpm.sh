#!/usr/bin/env bash
# Build the classicgames noarch RPM. RPM_RELEASE defaults to ZWIEGNET.1.el10.
# CI passes the next ZWIEGNET.N.el10 number.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$ROOT/work"
TOP="$ROOT/rpmbuild"
DIST="$ROOT/dist"
VERSION="$(tr -d '[:space:]' < "$ROOT/VERSION")"
PYVER="$(sed -n 's/^__version__ = "\([^"]*\)"/\1/p' "$ROOT/src/classicgames/version.py")"
RELEASE="${RPM_RELEASE:-ZWIEGNET.1.el10}"
[[ "$VERSION" =~ ^[0-9]+(\.[0-9]+)*$ ]]
[[ "$VERSION" == "$PYVER" ]]
[[ "$RELEASE" =~ ^ZWIEGNET\.[1-9][0-9]*\.el10$ ]]
command -v rpmbuild >/dev/null
command -v python3 >/dev/null
rm -rf "$WORK" "$TOP" "$DIST"
mkdir -p "$WORK/classicgames/packaging" "$TOP"/{BUILD,BUILDROOT,RPMS,SOURCES,SPECS,SRPMS} "$DIST"
cp -a "$ROOT/VERSION" "$ROOT/src" "$ROOT/tests" "$ROOT/man" "$ROOT/LICENSE" "$ROOT/README.md" "$ROOT/assets" "$WORK/classicgames/"
cp -a "$ROOT/packaging/linux" "$ROOT/packaging/classicgames.desktop" "$WORK/classicgames/packaging/"
find "$WORK" -type d -name __pycache__ -exec rm -rf {} +
tar -czf "$TOP/SOURCES/classicgames-$VERSION.tar.gz" -C "$WORK" classicgames
rpmbuild -ba "$ROOT/packaging/classicgames.spec" \
  --define "_topdir $TOP" \
  --define "classicgames_version $VERSION" \
  --define "classicgames_release $RELEASE"
find "$TOP/RPMS" "$TOP/SRPMS" -type f -name '*.rpm' -exec cp -v {} "$DIST/" \;
find "$DIST" -maxdepth 1 -type f -printf '%f\n' | sort
