#!/usr/bin/env bash
# shellcheck disable=SC2034

iso_name="bobrinux"
iso_label="BOBRINUX_$(date --date="@${SOURCE_DATE_EPOCH:-$(date +%s)}" +%Y%m)"
iso_publisher="Bobrinux Project <https://github.com/bobrick1012-sys/Bobrinux>"
iso_application="Bobrinux Live/Install Media (Timber Edition)"
iso_version="$(date --date="@${SOURCE_DATE_EPOCH:-$(date +%s)}" +%Y.%m.%d)"
install_dir="arch"
buildmodes=('iso')
bootmodes=('bios.syslinux.mbr' 'bios.syslinux.eltorito'
           'uefi-ia32.grub.esp' 'uefi-x64.grub.esp'
           'uefi-ia32.grub.eltorito' 'uefi-x64.grub.eltorito')
arch="x86_64"
pacman_conf="pacman.conf"
airootfs_image_type="squashfs"
airootfs_image_tool_options=('-comp' 'zstd' '-Xcompression-level' '15' '-b' '1M')
bootstrap_tarball_compression=('zstd' '-c' '-T0' '--auto-threads=logical' '--long' '-19')
file_permissions=(
  ["/etc/shadow"]="0:0:400"
  ["/etc/gshadow"]="0:0:400"
  ["/root"]="0:0:750"
  ["/usr/local/bin/bobrinux-installer"]="0:0:755"
  ["/usr/local/bin/bobrinux-live-init"]="0:0:755"
  ["/usr/local/bin/gnaw"]="0:0:755"
  ["/usr/local/bin/lodge"]="0:0:755"
  ["/usr/local/bin/dam-check"]="0:0:755"
  ["/usr/local/bin/bobrinux-theme"]="0:0:755"
  ["/usr/local/bin/bobrinux-welcome"]="0:0:755"
)
