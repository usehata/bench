#!/bin/bash
# Builds build/Splitter.app from Sources/. Needs the Swift of Xcode or of its command line tools.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build/Splitter.app/Contents/MacOS
swiftc -parse-as-library -o build/Splitter.app/Contents/MacOS/Splitter Sources/*.swift
cp Info.plist build/Splitter.app/Contents/Info.plist
echo "built build/Splitter.app"
