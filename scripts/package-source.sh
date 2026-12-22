#!/bin/sh
# Build the source tarball used by the Arch PKGBUILD and Void template.
# packaging/arch and packaging/void are left out so their checksums are stable.
set -eu
cd "$(dirname "$0")/.."
version=${1:-0.2.0-mejorado5}
file_version=${2:-0.2.0}
case "$version" in ''|*[!0-9A-Za-z.+~-]*) echo 'Invalid source version' >&2; exit 2;; esac
case "$file_version" in ''|*[!0-9A-Za-z.+~-]*) echo 'Invalid source file version' >&2; exit 2;; esac
top="open-parsec-mejorado-$version"
archive="open-parsec-$file_version-source.tar.gz"
mkdir -p dist
tar \
    --exclude='./dist' --exclude='./target' --exclude='./.git' --exclude='./local' \
    --exclude='./node_modules' --exclude='./bin' --exclude='./.githooks' \
    --exclude='*/__pycache__' --exclude='__pycache__' --exclude='*.pyc' \
    --exclude='*.env' --exclude='./settings.json' --exclude='./session.env' \
    --exclude='./packaging/arch' --exclude='./packaging/void' \
    --exclude='./packaging/openparsec/edid' \
    --exclude='./scripts/install-gnome-ipad.sh' \
    --exclude='./scripts/rollback-gnome-ipad.sh' \
    --exclude='./.cargo' \
    --transform="s,^\.,$top," -czf "dist/$archive" .
(cd dist && sha256sum "$archive" > "$archive.sha256")
printf 'Source: dist/%s\n' "$archive"
