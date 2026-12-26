#!/usr/bin/env bash
set -euo pipefail

upstream=TriptoAfsin/plugged
spec=plugged.spec
tag=$(gh api "repos/$upstream/releases/latest" --jq '.tag_name')
[[ $tag =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]]
version=${tag#v}
current=$(awk '$1 == "Version:" { print $2; exit }' "$spec")

if [[ $version == "$current" || $(printf '%s\n' "$current" "$version" | sort -V | tail -1) != "$version" ]]; then
    printf 'Already tracking Plugged %s.\n' "$current"
    exit 0
fi

commit=$(gh api "repos/$upstream/commits/$tag" --jq '.sha')
[[ $commit =~ ^[0-9a-f]{40}$ ]]
archive=$(mktemp)
trap 'unlink "$archive"' EXIT
curl -fsSL --retry 3 "https://codeload.github.com/$upstream/tar.gz/$commit" -o "$archive"
archive_version=$(tar -xOzf "$archive" "plugged-$commit/Cargo.toml" |
    python3 -c 'import sys, tomllib; print(tomllib.loads(sys.stdin.read())["workspace"]["package"]["version"])')
if [[ $archive_version != "$version" ]]; then
    printf 'Release %s contains Cargo workspace version %s.\n' "$tag" "$archive_version" >&2
    exit 1
fi
checksum=$(sha256sum "$archive" | cut -d ' ' -f 1)
date=$(LC_ALL=C date -u '+%a %b %d %Y')

sed -i -E \
    -e "s/^%global upstream_commit .*/%global upstream_commit $commit/" \
    -e "s/^%global upstream_sha256 .*/%global upstream_sha256 $checksum/" \
    -e "s/^Version:.*/Version:        $version/" \
    -e 's/^Release:.*/Release:        1%{?dist}/' \
    -e "/^%changelog$/a * $date Greg Procunier <49077358+gprocunier@users.noreply.github.com> - $version-1\n- Update to upstream $tag\n" \
    "$spec"
printf 'Tracking Plugged %s at %s.\n' "$version" "$commit"
