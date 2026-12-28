#!/usr/bin/env bash
# Build the bootable Bobrinux ISO using Docker (archlinux:latest) or native mkarchiso
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_DIR="${ROOT_DIR}/out"
WORK_DIR="${ROOT_DIR}/work"

# Sync installer & tools into archiso airootfs before building
mkdir -p "${ROOT_DIR}/archiso/airootfs/usr/share/bobrinux/installer" "${ROOT_DIR}/archiso/airootfs/usr/local/bin"
rm -rf "${ROOT_DIR}/archiso/airootfs/usr/share/bobrinux/installer/bobrinux_installer"
cp -a "${ROOT_DIR}/installer/bobrinux_installer" "${ROOT_DIR}/archiso/airootfs/usr/share/bobrinux/installer/"
for tool in gnaw lodge dam-check bobrinux-theme bobrinux-welcome; do
    install -m 755 "${ROOT_DIR}/tools/${tool}" "${ROOT_DIR}/archiso/airootfs/usr/local/bin/${tool}"
done

mkdir -p "$OUT_DIR"

if command -v mkarchiso >/dev/null 2>&1; then
    echo "🦫 Building Bobrinux ISO natively with mkarchiso..."
    sudo mkarchiso -v -w "$WORK_DIR" -o "$OUT_DIR" "${ROOT_DIR}/archiso"
elif command -v docker >/dev/null 2>&1; then
    echo "🦫 mkarchiso not found locally — building inside archlinux:latest container..."
    docker run --rm --privileged \
        -v "${ROOT_DIR}:/build" \
        -w /build \
        archlinux:latest \
        bash -c "
            set -euo pipefail
            pacman -Syu --noconfirm archiso grub
            mkarchiso -v -w /tmp/bobrinux-work -o /build/out /build/archiso
            cd /build/out && sha256sum bobrinux-*.iso > SHA256SUMS
        "
else
    echo "Error: neither mkarchiso nor docker is installed." >&2
    exit 1
fi

echo "✅ Bobrinux ISO ready in: ${OUT_DIR}"
ls -lh "${OUT_DIR}"
