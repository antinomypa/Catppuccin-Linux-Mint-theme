#!/bin/sh
set -eu
src="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
dest="${XDG_DATA_HOME:-$HOME/.local/share}/themes"
mkdir -p "$dest"
for d in "$src"/Mint-Y-*; do
    [ -d "$d" ] || continue
    name=$(basename "$d")
    rm -rf "$dest/$name"
    cp -a "$d" "$dest/$name"
    echo "installed $name"
done
