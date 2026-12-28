"""Package bundle definitions for Bobrinux DamBuilder."""

from __future__ import annotations

from .models import GpuVendor, InstallConfig

BASE_PACKAGES: list[str] = [
    "base",
    "base-devel",
    "linux-firmware",
    "amd-ucode",
    "intel-ucode",
    "mkinitcpio",
    "sudo",
    "polkit",
    "networkmanager",
    "bluez",
    "bluez-utils",
    "ufw",
    "openssh",
    "efibootmgr",
    "dosfstools",
    "e2fsprogs",
    "btrfs-progs",
    "zram-generator",
    "earlyoom",
    "plymouth",
    "pipewire",
    "pipewire-alsa",
    "pipewire-pulse",
    "pipewire-jack",
    "wireplumber",
    "sof-firmware",
    "noto-fonts",
    "noto-fonts-cjk",
    "noto-fonts-emoji",
    "ttf-jetbrains-mono-nerd",
]

GNOME_PACKAGES: list[str] = [
    "gdm",
    "gnome-shell",
    "gnome-control-center",
    "gnome-settings-daemon",
    "gnome-session",
    "gnome-keyring",
    "gnome-tweaks",
    "gnome-themes-extra",
    "gnome-text-editor",
    "gnome-calculator",
    "gnome-calendar",
    "gnome-clocks",
    "gnome-system-monitor",
    "gnome-disk-utility",
    "nautilus",
    "file-roller",
    "loupe",
    "papers",
    "ptyxis",
    "gvfs",
    "gvfs-mtp",
    "xdg-desktop-portal",
    "xdg-desktop-portal-gnome",
    "xdg-user-dirs",
    "xdg-user-dirs-gtk",
    "dconf",
    "python",
    "python-gobject",
    "gtk4",
    "libadwaita",
]

GAMING_PACKAGES: list[str] = [
    "steam",
    "lutris",
    "gamemode",
    "lib32-gamemode",
    "mangohud",
    "lib32-mangohud",
    "gamescope",
    "wine-staging",
    "winetricks",
    "vulkan-icd-loader",
    "lib32-vulkan-icd-loader",
    "mesa",
    "lib32-mesa",
    "vulkan-tools",
    "mesa-utils",
]

DAILY_PACKAGES: list[str] = [
    "firefox",
    "libreoffice-fresh",
    "keepassxc",
    "flatpak",
    "mpv",
    "curl",
    "wget",
    "zip",
    "unzip",
    "p7zip",
]

WORKSHOP_DEV_PACKAGES: list[str] = [
    "git",
    "neovim",
    "tmux",
    "jq",
    "ripgrep",
    "fd",
    "btop",
    "fastfetch",
    "starship",
    "docker",
    "docker-compose",
    "podman",
    "distrobox",
    "nodejs",
    "npm",
    "go",
    "rustup",
    "clang",
    "cmake",
    "sqlite",
]

WORKSHOP_CREATIVE_PACKAGES: list[str] = [
    "gimp",
    "inkscape",
    "blender",
    "obs-studio",
]

WORKSHOP_VM_PACKAGES: list[str] = [
    "qemu-full",
    "libvirt",
    "virt-manager",
    "dnsmasq",
    "wireshark-cli",
    "nmap",
]

GPU_PACKAGES: dict[GpuVendor, list[str]] = {
    "amd": ["mesa", "lib32-mesa", "vulkan-radeon", "lib32-vulkan-radeon", "libva-mesa-driver"],
    "intel": ["mesa", "lib32-mesa", "vulkan-intel", "lib32-vulkan-intel", "intel-media-driver"],
    "nvidia": ["nvidia-dkms", "nvidia-utils", "lib32-nvidia-utils", "nvidia-settings"],
    "virtual": ["mesa", "lib32-mesa", "qemu-guest-agent"],
    "auto": [
        "mesa",
        "lib32-mesa",
        "vulkan-radeon",
        "lib32-vulkan-radeon",
        "vulkan-intel",
        "lib32-vulkan-intel",
    ],
}


def resolve_packages(config: InstallConfig) -> list[str]:
    """Compute the deduplicated, ordered list of packages for a given install config."""
    pkgs: list[str] = []
    pkgs.extend(BASE_PACKAGES)
    pkgs.append(config.kernel)
    pkgs.append(f"{config.kernel}-headers")

    if config.bootloader == "grub":
        pkgs.extend(["grub", "os-prober"])
    if config.encrypt_luks:
        pkgs.append("cryptsetup")
    if config.filesystem == "btrfs" and config.enable_snapshots:
        pkgs.append("snapper")

    pkgs.extend(GNOME_PACKAGES)
    pkgs.extend(GPU_PACKAGES.get(config.gpu_vendor, GPU_PACKAGES["auto"]))

    if config.pack_gaming:
        pkgs.extend(GAMING_PACKAGES)
    if config.pack_daily:
        pkgs.extend(DAILY_PACKAGES)
    if config.pack_workshop_dev:
        pkgs.extend(WORKSHOP_DEV_PACKAGES)
    if config.pack_workshop_creative:
        pkgs.extend(WORKSHOP_CREATIVE_PACKAGES)
    if config.pack_workshop_vm:
        pkgs.extend(WORKSHOP_VM_PACKAGES)

    # Deduplicate preserving order
    seen: set[str] = set()
    ordered: list[str] = []
    for pkg in pkgs:
        if pkg not in seen:
            seen.add(pkg)
            ordered.append(pkg)
    return ordered
