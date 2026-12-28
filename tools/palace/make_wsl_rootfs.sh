#!/bin/bash
# Linux di cm-FeedLab per WSL: Ubuntu Base 24.04 (Canonical, ~30 MB) + Palace in /opt/palace, utente root,
# niente PATH di Windows. Uso: sudo bash make_wsl_rootfs.sh <palace-...-linux-x86_64.tar.gz> <uscita.tar.gz>
set -euo pipefail
PAL=$(readlink -f "$1"); OUT=$(readlink -f "$2"); W=$(mktemp -d)
BASE=https://cdimage.ubuntu.com/ubuntu-base/releases/24.04/release
F=$(curl -fsSL "$BASE/" | grep -o 'ubuntu-base-24\.04[.0-9]*-base-amd64\.tar\.gz' | sort -V | tail -1)
curl -fsSL -o "$W/$F" "$BASE/$F"
curl -fsSL "$BASE/SHA256SUMS" | grep " \*\?$F\$" | sed "s| \*\?$F| $W/$F|" | sha256sum -c -
mkdir "$W/root" && tar -C "$W/root" -xzf "$W/$F"
tar -C "$W/root/opt" -xzf "$PAL"
printf '[user]\ndefault=root\n[interop]\nappendWindowsPath=false\n[boot]\nsystemd=false\n' > "$W/root/etc/wsl.conf"
echo "cm-FeedLab: Ubuntu Base ($F) + Palace $(cat "$W/root/opt/palace/VERSION")" > "$W/root/etc/cm-feedlab"
tar -C "$W/root" --numeric-owner -czf "$OUT" .
ls -la "$OUT"
