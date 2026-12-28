#!/usr/bin/env bash
# Validate Bobrinux repository structure, shell scripts, JSON/XML, and Python code
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

echo "🔍 Checking required archiso & project files..."
required=(
    "archiso/profiledef.sh"
    "archiso/pacman.conf"
    "archiso/packages.x86_64"
    "archiso/bootstrap_packages.x86_64"
    "archiso/grub/grub.cfg"
    "archiso/efiboot/loader/loader.conf"
    "archiso/airootfs/etc/os-release"
    "archiso/airootfs/etc/dconf/db/local.d/00-bobrinux"
    "archiso/airootfs/etc/sysctl.d/99-bobrinux-gaming.conf"
    "archiso/airootfs/usr/share/backgrounds/bobrinux/bobrinux-dark.jpg"
    "archiso/airootfs/usr/share/backgrounds/bobrinux/bobrinux-light.jpg"
    "archiso/airootfs/usr/share/pixmaps/bobrinux.png"
    "archiso/airootfs/usr/share/icons/hicolor/scalable/apps/bobrinux.svg"
    "installer/bobrinux_installer/app.py"
    "installer/bobrinux_installer/backend.py"
    "tools/gnaw"
    "tools/lodge"
    "tools/dam-check"
    "tools/bobrinux-theme"
    "tools/bobrinux-welcome"
)
for f in "${required[@]}"; do
    if [ ! -f "$f" ]; then
        echo "❌ Missing required file: $f" >&2
        exit 1
    fi
done

echo "🐚 Checking bash syntax..."
for shfile in \
    scripts/*.sh \
    archiso/profiledef.sh \
    archiso/airootfs/usr/local/bin/bobrinux-live-init \
    archiso/airootfs/usr/local/bin/bobrinux-installer \
    tools/gnaw tools/lodge tools/dam-check tools/bobrinux-theme; do
    bash -n "$shfile"
done

echo "🐍 Checking Python syntax..."
python3 -m py_compile \
    installer/bobrinux_installer/*.py \
    tools/bobrinux-welcome \
    tests/test_installer.py

echo "📄 Validating XML & JSONC..."
python3 - <<'PY'
import json
import xml.etree.ElementTree as ET

ET.parse("archiso/airootfs/usr/share/gnome-background-properties/bobrinux-wallpapers.xml")
ET.parse("branding/artwork/bobrinux.svg")
with open("branding/fastfetch/config.jsonc", encoding="utf-8") as fh:
    json.load(fh)
print("XML, SVG, and fastfetch JSON valid.")
PY

echo "📋 Checking archiso packages.x86_64 for duplicates..."
dups="$(grep -vE '^\s*(#|$)' archiso/packages.x86_64 | sort | uniq -d || true)"
if [ -n "$dups" ]; then
    echo "❌ Duplicate packages in packages.x86_64:" >&2
    echo "$dups" >&2
    exit 1
fi

echo "✅ All Bobrinux static checks passed!"
