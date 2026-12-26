spec ?= $(CURDIR)/plugged.spec
outdir ?= $(CURDIR)/dist

.PHONY: srpm
srpm:
	command -v cargo >/dev/null || dnf -y install cargo
	./scripts/make-srpm.sh "$(spec)" "$(outdir)"
