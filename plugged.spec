%global app_id io.github.TriptoAfsin.Plugged
%global upstream_commit 7f11c11d97562381e62ec2a8cf9d0b30ad4a9856
%global upstream_sha256 ad50cc66ff651484839a58956dbdecf655fef9a9bce6372faa95f15975df9f37
%if "%{?__isa_bits}" == "64"
%global soname_suffix ()(64bit)
%endif
%if 0%{?fedora}
%global cargo_profile rpm
%else
%global cargo_profile release
%endif

Name:           plugged
Version:        1.0.1
Release:        1%{?dist}
Summary:        Inspect connected hardware and link speeds
# Plugged and the Rust dependencies linked into the Linux binary.
License:        AGPL-3.0-or-later AND Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND CC0-1.0 AND ISC AND MIT AND MPL-2.0 AND Unicode-3.0 AND Unlicense AND Zlib
URL:            https://github.com/TriptoAfsin/plugged
Source0:        %{url}/archive/%{upstream_commit}/%{name}-%{upstream_commit}.tar.gz
# Created from Cargo.lock by scripts/make-srpm.sh. Plugged uses a patched GPUI.
Source1:        %{name}-%{version}-vendor.tar.gz
Patch0:         desktop-metadata.patch

BuildRequires:  appstream
BuildRequires:  desktop-file-utils
BuildRequires:  gcc
BuildRequires:  rust >= 1.95
%if 0%{?fedora}
BuildRequires:  cargo-rpm-macros
%else
BuildRequires:  cargo >= 1.95
%endif
BuildRequires:  pkgconfig(fontconfig)
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(wayland-client)
BuildRequires:  pkgconfig(xcb)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(xkbcommon-x11)
BuildRequires:  /usr/bin/hardlink

# GPUI loads these libraries at runtime. Use providers from the primary
# repository metadata so DNF can install them on a minimal system.
Requires:       libfontconfig.so.1%{?soname_suffix}
Requires:       libwayland-client.so.0%{?soname_suffix}
Requires:       libvulkan.so.1%{?soname_suffix}
Requires:       hicolor-icon-theme
Recommends:     mesa-vulkan-drivers%{?_isa}
# The upstream update check and optional desktop and hardware helpers.
Requires:       /usr/bin/curl
Recommends:     /usr/bin/xdg-open
Recommends:     /usr/bin/udisksctl
Recommends:     /usr/bin/iw
Suggests:       /usr/bin/xrandr

%description
Plugged shows connected devices, the links they use, and whether those
links are running at full speed. It includes a desktop application and a
command-line interface for reporting on USB, PCIe, storage, memory,
displays, and network hardware.

%prep
%autosetup -p1 -a1 -n %{name}-%{upstream_commit}
%if 0%{?fedora}
%cargo_prep -v rpm-vendor
%else
mkdir -p .cargo
cat > .cargo/config.toml <<'CARGO'
[source.crates-io]
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "rpm-vendor"

[net]
offline = true

[profile.release]
debug = 2
strip = "none"

[build]
rustflags = ["-Cforce-frame-pointers=yes", "-Clink-arg=-Wl,-z,relro,-z,now"]
CARGO
%endif

%build
%if 0%{?fedora}
%cargo_build -- --locked -p plugged

# Fedora's Rust RPM dependency generator reads cargo-vendor.txt.
%cargo_vendor_manifest
%else
cargo build --offline --locked --release %{?_smp_mflags} -p plugged
%endif
cargo tree --offline --locked -p plugged --edges no-build,no-dev,no-proc-macro \
    --prefix none --format '{p}|{l}' > dependency-licenses.txt
LC_ALL=C sed -E 's/ \([^)]*\)\|/|/; s/ \(\*\)$//' dependency-licenses.txt | \
    LC_ALL=C sort -u > LICENSE.dependencies
mkdir -p dependency-licenses
while IFS='|' read -r package license; do
    crate_dir="rpm-vendor/${package/ v/-}"
    if [ -d "$crate_dir" ]; then
        # self_cell offers Apache-2.0 as the alternative used here.
        find "$crate_dir" -maxdepth 1 -type f \
            \( -iname 'license*' -o -iname 'copying*' -o -iname 'copyright*' \
               -o -iname 'notice*' -o -name 'UNLICENSE*' \) \
            ! -path '*/self_cell-*/LICENSE-GPLv2' \
            -exec cp --parents -t dependency-licenses {} +
    fi
done < LICENSE.dependencies
cp --parents vendor/gpui-0.2.2/LICENSE-APACHE dependency-licenses/

%install
install -Dm0755 target/%{cargo_profile}/plugged %{buildroot}%{_bindir}/plugged
desktop-file-install --dir=%{buildroot}%{_datadir}/applications \
    packaging/linux/%{app_id}.desktop
install -Dm0644 packaging/linux/%{app_id}.metainfo.xml \
    %{buildroot}%{_datadir}/metainfo/%{app_id}.metainfo.xml
for icon in packaging/linux/icons/hicolor/*/apps/%{app_id}.*; do
    install -Dm0644 "$icon" "%{buildroot}%{_datadir}/${icon#packaging/linux/}"
done
license_dir=%{buildroot}%{_licensedir}/%{name}
install -d "$license_dir"
cp -a dependency-licenses "$license_dir/"
hardlink -qt "$license_dir/dependency-licenses"

%check
%if 0%{?fedora}
%cargo_test -- --locked --workspace
%else
cargo test --offline --locked --release %{?_smp_mflags} --workspace
%endif
test "$(%{buildroot}%{_bindir}/plugged --version)" = "plugged %{version}"
desktop-file-validate %{buildroot}%{_datadir}/applications/%{app_id}.desktop
appstreamcli validate --no-net %{buildroot}%{_datadir}/metainfo/%{app_id}.metainfo.xml

%files
%license LICENSE NOTICE LICENSE.dependencies
%if 0%{?fedora}
%license cargo-vendor.txt
%endif
%license %{_licensedir}/%{name}/dependency-licenses
%doc README.md CHANGELOG.md
%{_bindir}/plugged
%{_datadir}/applications/%{app_id}.desktop
%{_datadir}/metainfo/%{app_id}.metainfo.xml
%{_datadir}/icons/hicolor/*/apps/%{app_id}.*

%changelog
* Fri Jan 01 2027 Greg Procunier <49077358+gprocunier@users.noreply.github.com> - 1.0.1-1
- Update to upstream v1.0.1

* Wed Dec 30 2026 Greg Procunier <49077358+gprocunier@users.noreply.github.com> - 1.0.0-1
- Update to upstream v1.0.0

* Tue Dec 29 2026 Greg Procunier <49077358+gprocunier@users.noreply.github.com> - 0.9.10-1
- Update to upstream v0.9.10

* Mon Dec 28 2026 Greg Procunier <49077358+gprocunier@users.noreply.github.com> - 0.9.9-1
- Update to upstream v0.9.9

* Mon Dec 28 2026 Greg Procunier <49077358+gprocunier@users.noreply.github.com> - 0.9.7-1
- Update to upstream v0.9.7

* Sun Dec 27 2026 Greg Procunier <49077358+gprocunier@users.noreply.github.com> - 0.9.6-1
- Update to upstream v0.9.6

* Sun Dec 27 2026 Greg Procunier <49077358+gprocunier@users.noreply.github.com> - 0.9.5-1
- Update to upstream v0.9.5

* Sat Dec 26 2026 Greg Procunier <49077358+gprocunier@users.noreply.github.com> - 0.9.3-1
- Update to upstream v0.9.3

* Fri Dec 25 2026 Plugged Fedora Packaging <noreply@local.invalid> - 0.9.1-1
- Build Plugged from locked Rust sources for Fedora and Enterprise Linux
