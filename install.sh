#!/bin/sh
set -eu
src="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"

usage() {
    cat <<EOF
Usage: $0 [--user|--system]

  --user     install to \${XDG_DATA_HOME:-~/.local/share}/themes (default)
  --system   install to /usr/share/themes (requires root, e.g. sudo $0 --system)

Apps running as root (Software Sources, Timeshift, Driver Manager, ...) can
only see system-wide themes, so use --system if you want those themed too.
EOF
}

mode=user
while [ $# -gt 0 ]; do
    case "$1" in
        --user) mode=user ;;
        --system) mode=system ;;
        -h|--help) usage; exit 0 ;;
        *) echo "Unknown option: $1" >&2; usage >&2; exit 2 ;;
    esac
    shift
done

if [ "$mode" = system ]; then
    if [ "$(id -u)" -ne 0 ]; then
        echo "Error: --system requires root privileges." >&2
        echo "Try: sudo $0 --system" >&2
        exit 1
    fi
    dest=/usr/share/themes
else
    dest="${XDG_DATA_HOME:-$HOME/.local/share}/themes"
fi

mkdir -p "$dest"
for d in "$src"/Mint-Y-*; do
    [ -d "$d" ] || continue
    name=$(basename "$d")
    rm -rf "$dest/$name"
    cp -a "$d" "$dest/$name"
    if [ "$mode" = system ]; then
        # cp -a keeps the source owner; system themes should belong to root.
        chown -R root:root "$dest/$name"
    fi
    echo "installed $name -> $dest/$name"
done
