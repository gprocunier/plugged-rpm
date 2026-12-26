# Plugged RPMs

RPM packaging for the [Plugged hardware inspector](https://github.com/TriptoAfsin/plugged).
The [COPR project](https://copr.fedorainfracloud.org/coprs/greg-at-redhat/plugged/)
targets Fedora 44 and 45, CentOS Stream 10, EPEL 10, and RHEL 10 with EPEL on x86_64.

## Install and run

With the DNF COPR plugin installed, enable the repo and install Plugged. On
Fedora, DNF selects the chroot for the installed release.

```bash
sudo dnf copr enable greg-at-redhat/plugged
sudo dnf install plugged
plugged --version
plugged
```

On CentOS Stream 10, append `centos-stream-10-x86_64` to the `dnf copr enable`
command to select the Stream build. With EPEL enabled, use
`rhel+epel-10-x86_64` for the build targeting RHEL 10 or
`epel-10-x86_64` for the EPEL 10 build.

## Release builds

GitHub Actions checks upstream's latest stable release every six hours. It updates
`plugged.spec` with the release version, commit, and archive checksum, then pushes
a `plugged-VERSION` tag. COPR's GitHub tag-creation webhook builds the tagged
revision. The workflow leaves existing release tags in place and makes an
occasional maintenance commit to keep scheduled checks active. GitHub Actions
uses its repository token to publish tags. The webhook is scoped to the Plugged
COPR project.

To retry a failed build of an existing tag, use **Rebuild** on that build's COPR
page. Running the GitHub workflow again checks for a newer upstream release.

## Local build and test

From the repository root on Fedora, install the build tools and run:

```bash
sudo dnf install cargo curl git gzip make rpm-build tar
make -f .copr/Makefile srpm
rpm --checksig --nosignature dist/plugged-*.src.rpm
sudo dnf builddep dist/plugged-*.src.rpm
rpmbuild --rebuild --nosignature dist/plugged-*.src.rpm
```

`.copr/Makefile` is the source build entry point. `scripts/make-srpm.sh` verifies
the upstream archive and vendors crates from `Cargo.lock`. Source preparation
requires network access. The binary RPM build runs offline with Rust 1.95 or newer.
No environment variables are required for local builds.

Upstream Rust code and unit tests are under `crates/`, fixtures under
`tests/fixtures/`, and desktop assets under `assets/` and `packaging/linux/`
in the source archive. The RPM build runs the workspace tests, checks the CLI
version, and validates the desktop entry and AppStream metadata.
