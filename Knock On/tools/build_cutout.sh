#!/bin/bash
# Build tools/cutout (Apple Vision cut-outs). The CommandLineTools swiftc trips over a duplicate SwiftBridging module map
# ("redefinition of module SwiftBridging"); a VFS overlay swaps bridging.modulemap for an empty file just for this compile.
set -euo pipefail
cd "$(dirname "$0")"
T=$(mktemp -d)
: > "$T/empty.modulemap"
printf '{ "version": 0, "case-sensitive": "false", "roots": [ { "name": "/Library/Developer/CommandLineTools/usr/include/swift", "type": "directory", "contents": [ { "name": "bridging.modulemap", "type": "file", "external-contents": "%s/empty.modulemap" } ] } ] }\n' "$T" > "$T/overlay.yaml"
swiftc -O -vfsoverlay "$T/overlay.yaml" cutout.swift -o cutout
rm -rf "$T"
echo "built $(pwd)/cutout"
