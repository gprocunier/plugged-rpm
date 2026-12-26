#!/usr/bin/env bash
set -euo pipefail

spec=$(realpath -- "${1:-plugged.spec}")
outdir=$(realpath -m -- "${2:-dist}")
commit=$(awk '$1 == "%global" && $2 == "upstream_commit" { print $3; exit }' "$spec")
checksum=$(awk '$1 == "%global" && $2 == "upstream_sha256" { print $3; exit }' "$spec")
version=$(awk '$1 == "Version:" { print $2; exit }' "$spec")
[[ $commit =~ ^[0-9a-f]{40}$ && $checksum =~ ^[0-9a-f]{64}$ && $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]

topdir=$(mktemp -d)
trap 'rm -rf -- "$topdir"' EXIT
mkdir -p "$topdir/SOURCES" "$outdir"
archive="plugged-$commit.tar.gz"
curl -fsSL --retry 3 "https://codeload.github.com/TriptoAfsin/plugged/tar.gz/$commit" \
    -o "$topdir/SOURCES/$archive"
(
    cd "$topdir/SOURCES"
    printf '%s  %s\n' "$checksum" "$archive" | sha256sum --check
)
cp "$(dirname -- "$spec")/desktop-metadata.patch" "$topdir/SOURCES/"
tar -xzf "$topdir/SOURCES/$archive" -C "$topdir"
(
    cd "$topdir/plugged-$commit"
    cargo vendor --locked --versioned-dirs rpm-vendor >/dev/null
    tar --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner \
        -cf - rpm-vendor | gzip -n > "$topdir/SOURCES/plugged-$version-vendor.tar.gz"
)

rpmbuild -bs --define "_topdir $topdir" --define 'dist %{nil}' "$spec"
rpm --checksig --nosignature "$topdir"/SRPMS/*.src.rpm
install -m0644 "$topdir"/SRPMS/*.src.rpm "$outdir/"
