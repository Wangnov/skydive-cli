PREFIX ?= $(HOME)/.local
.PHONY: all install test
all: skydive
skydive: skydive.swift
	xcrun swiftc -O $< -o $@
test: skydive
	/bin/bash test.sh
install: skydive
	install -d "$(PREFIX)/bin"
	test ! -e "$(PREFIX)/bin/skydive" && test ! -L "$(PREFIX)/bin/skydive"
	install -m 755 skydive "$(PREFIX)/bin/skydive"
