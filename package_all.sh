#!/bin/sh
# Builds both extensions: the color themes (repo root) and Spanish Icons (spanish-icons/).
set -e
python3 build.py && python3 build_icons.py
rm -rf spanish-icons/icons && cp -r icons spanish-icons/icons
npx -y @vscode/vsce package
(cd spanish-icons && npx -y @vscode/vsce package)
