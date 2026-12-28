#!/usr/bin/env bash
# Boot the built Bobrinux ISO in QEMU (UEFI via OVMF if available)
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ISO_PATH="${1:-$(ls -t "${ROOT_DIR}"/out/bobrinux-*.iso 2>/dev/null | head -n 1 || true)}"

if [ -z "$ISO_PATH" ] || [ ! -f "$ISO_PATH" ]; then
    echo "Error: ISO file not found. Run scripts/build-iso.sh first or pass path as argument." >&2
    exit 1
fi

DISK_IMG="${ROOT_DIR}/out/bobrinux-test-disk.qcow2"
if [ ! -f "$DISK_IMG" ]; then
    qemu-img create -f qcow2 "$DISK_IMG" 32G
fi

QEMU_ARGS=(
    -m 4096
    -smp 4
    -enable-kvm
    -cpu host
    -vga virtio
    -display gtk
    -cdrom "$ISO_PATH"
    -drive "file=${DISK_IMG},if=virtio,format=qcow2"
    -boot order=d
)

OVMF_CODE="/usr/share/edk2/x64/OVMF_CODE.4m.fd"
[ -f "$OVMF_CODE" ] || OVMF_CODE="/usr/share/OVMF/OVMF_CODE.fd"
if [ -f "$OVMF_CODE" ]; then
    QEMU_ARGS+=(-drive "if=pflash,format=raw,readonly=on,file=${OVMF_CODE}")
fi

echo "🦫 Booting Bobrinux ISO in QEMU: $ISO_PATH"
exec qemu-system-x86_64 "${QEMU_ARGS[@]}"
