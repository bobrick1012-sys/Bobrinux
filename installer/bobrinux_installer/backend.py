"""Installation plan generator and executor for Bobrinux DamBuilder."""

from __future__ import annotations

from pathlib import Path
import shlex
import subprocess
import time
from typing import Callable

from .models import InstallConfig, InstallStep
from .packages import resolve_packages

MOUNT_ROOT = "/mnt"
CRYPT_NAME = "bobrinux_crypt"

LogCallback = Callable[[str], None]
ProgressCallback = Callable[[float, str], None]


def is_uefi_boot() -> bool:
    """Return True if the host is currently booted in UEFI mode."""
    return Path("/sys/firmware/efi/efivars").exists()


def detect_vm_vendor() -> str:
    """Return virtualization vendor (kvm/qemu/oracle/vmware) or empty string on bare metal."""
    try:
        proc = subprocess.run(["systemd-detect-virt"], capture_output=True, text=True, timeout=2)
        val = proc.stdout.strip()
        if proc.returncode == 0 and val and val != "none":
            return val
    except Exception:
        pass
    return ""


def partition_paths(disk_path: str) -> tuple[str, str]:
    """Return (boot_or_efi_part, root_part) matching NVMe/MMC (`p1`/`p2`) or SATA/VirtIO (`1`/`2`)."""
    sep = "p" if disk_path[-1].isdigit() else ""
    return f"{disk_path}{sep}1", f"{disk_path}{sep}2"


def build_install_plan(config: InstallConfig, uefi: bool | None = None) -> list[InstallStep]:
    """Build deterministic step-by-step commands for installing Bobrinux."""
    if uefi is None:
        uefi = is_uefi_boot()
    boot_part, raw_root_part = partition_paths(config.disk_path)
    root_dev = f"/dev/mapper/{CRYPT_NAME}" if config.encrypt_luks else raw_root_part
    packages = resolve_packages(config)
    vm_vendor = detect_vm_vendor()
    if vm_vendor in ("kvm", "qemu"):
        for p in ("qemu-guest-agent", "spice-vdagent"):
            if p not in packages:
                packages.append(p)
    elif vm_vendor == "oracle" and "virtualbox-guest-utils" not in packages:
        packages.append("virtualbox-guest-utils")
    elif vm_vendor == "vmware" and "open-vm-tools" not in packages:
        packages.append("open-vm-tools")

    steps: list[InstallStep] = []

    # 1. Partition disk (GPT: 512MiB EFI for UEFI, or 1MiB BIOS Boot for Legacy BIOS + rest root)
    if uefi:
        part1_cmd = ["sgdisk", "-n", "1:0:+512M", "-t", "1:ef00", "-c", "1:BOBRINUX_EFI", config.disk_path]
    else:
        part1_cmd = ["sgdisk", "-n", "1:0:+1M", "-t", "1:ef02", "-c", "1:BOBRINUX_BIOS", config.disk_path]

    steps.append(
        InstallStep(
            step_id="partition",
            title_uk="Розмічаємо колоди (GPT-розділи)",
            title_en="Carving logs (GPT partitioning)",
            commands=[
                ["sgdisk", "--zap-all", config.disk_path],
                part1_cmd,
                ["sgdisk", "-n", "2:0:0", "-t", "2:8300", "-c", "2:BOBRINUX_ROOT", config.disk_path],
                ["partprobe", config.disk_path],
            ],
        )
    )

    # 2. Optional LUKS2 encryption
    if config.encrypt_luks:
        steps.append(
            InstallStep(
                step_id="luks",
                title_uk="Захищаємо хатку шифруванням LUKS2",
                title_en="Securing lodge with LUKS2 encryption",
                commands=[
                    ["cryptsetup", "luksFormat", "--type", "luks2", "--batch-mode", raw_root_part],
                    ["cryptsetup", "open", raw_root_part, CRYPT_NAME],
                ],
            )
        )

    # 3. Format & mount filesystems
    fs_cmds: list[list[str]] = []
    if uefi:
        fs_cmds.append(["mkfs.fat", "-F32", "-n", "EFI", boot_part])

    if config.filesystem == "btrfs":
        btrfs_opts = "noatime,compress=zstd:3,space_cache=v2,discard=async"
        fs_cmds.extend(
            [
                ["mkfs.btrfs", "-f", "-L", "BOBRINUX", root_dev],
                ["mount", root_dev, MOUNT_ROOT],
                ["btrfs", "subvolume", "create", f"{MOUNT_ROOT}/@"],
                ["btrfs", "subvolume", "create", f"{MOUNT_ROOT}/@home"],
                ["btrfs", "subvolume", "create", f"{MOUNT_ROOT}/@log"],
                ["btrfs", "subvolume", "create", f"{MOUNT_ROOT}/@pkg"],
                ["btrfs", "subvolume", "create", f"{MOUNT_ROOT}/@snapshots"],
                ["umount", MOUNT_ROOT],
                ["mount", "-o", f"{btrfs_opts},subvol=@", root_dev, MOUNT_ROOT],
                [
                    "mkdir",
                    "-p",
                    f"{MOUNT_ROOT}/home",
                    f"{MOUNT_ROOT}/var/log",
                    f"{MOUNT_ROOT}/var/cache/pacman/pkg",
                    f"{MOUNT_ROOT}/.snapshots",
                    f"{MOUNT_ROOT}/boot",
                ],
                ["mount", "-o", f"{btrfs_opts},subvol=@home", root_dev, f"{MOUNT_ROOT}/home"],
                ["mount", "-o", f"{btrfs_opts},subvol=@log", root_dev, f"{MOUNT_ROOT}/var/log"],
                ["mount", "-o", f"{btrfs_opts},subvol=@pkg", root_dev, f"{MOUNT_ROOT}/var/cache/pacman/pkg"],
                ["mount", "-o", f"{btrfs_opts},subvol=@snapshots", root_dev, f"{MOUNT_ROOT}/.snapshots"],
            ]
        )
    else:
        fs_cmds.extend(
            [
                ["mkfs.ext4", "-F", "-L", "BOBRINUX", root_dev],
                ["mount", root_dev, MOUNT_ROOT],
                ["mkdir", "-p", f"{MOUNT_ROOT}/boot"],
            ]
        )

    if uefi:
        fs_cmds.append(["mount", boot_part, f"{MOUNT_ROOT}/boot"])

    steps.append(
        InstallStep(
            step_id="filesystems",
            title_uk=f"Укладаємо греблю ({config.filesystem.upper()})",
            title_en=f"Laying dam filesystem ({config.filesystem.upper()})",
            commands=fs_cmds,
        )
    )

    # 4. Install base + desktop + selected Beaver Packs
    steps.append(
        InstallStep(
            step_id="pacstrap",
            title_uk=f"Звозимо пакунки ({len(packages)} шт.)",
            title_en=f"Hauling packages ({len(packages)} pkgs)",
            commands=[["pacstrap", "-K", MOUNT_ROOT, *packages]],
        )
    )

    # 5. fstab + locale + hostname + timezone + user
    locale_lines = f"en_US.UTF-8 UTF-8\n{config.locale} UTF-8\n"
    optional_groups = ["video", "audio", "storage", "optical", "input", "kvm"]
    if config.pack_gaming:
        optional_groups.append("gamemode")
    if config.pack_workshop_dev:
        optional_groups.append("docker")
    if config.pack_workshop_vm:
        optional_groups.append("libvirt")
    group_loop = (
        f"for g in {' '.join(optional_groups)}; do "
        f"getent group \"$g\" >/dev/null 2>&1 && usermod -aG \"$g\" {shlex.quote(config.username)} || true; "
        "done"
    )

    cfg_cmds: list[list[str]] = [
        ["sh", "-c", f"genfstab -U {shlex.quote(MOUNT_ROOT)} >> {shlex.quote(MOUNT_ROOT + '/etc/fstab')}"],
        ["arch-chroot", MOUNT_ROOT, "ln", "-sf", f"/usr/share/zoneinfo/{config.timezone}", "/etc/localtime"],
        ["arch-chroot", MOUNT_ROOT, "hwclock", "--systohc"],
        [
            "arch-chroot",
            MOUNT_ROOT,
            "sh",
            "-c",
            f"printf %s {shlex.quote(locale_lines)} > /etc/locale.gen && locale-gen",
        ],
        [
            "arch-chroot",
            MOUNT_ROOT,
            "sh",
            "-c",
            f"printf '%s\\n' {shlex.quote('LANG=' + config.locale)} > /etc/locale.conf",
        ],
        [
            "arch-chroot",
            MOUNT_ROOT,
            "sh",
            "-c",
            f"printf '%s\\n' {shlex.quote(config.hostname)} > /etc/hostname",
        ],
        [
            "arch-chroot",
            MOUNT_ROOT,
            "useradd",
            "-m",
            "-G",
            "wheel",
            "-c",
            config.full_name,
            "-s",
            "/bin/bash",
            config.username,
        ],
        [
            "arch-chroot",
            MOUNT_ROOT,
            "sh",
            "-c",
            group_loop,
        ],
        [
            "arch-chroot",
            MOUNT_ROOT,
            "sh",
            "-c",
            "printf '%s\\n' '%wheel ALL=(ALL:ALL) ALL' > /etc/sudoers.d/10-wheel && chmod 440 /etc/sudoers.d/10-wheel",
        ],
    ]
    if config.autologin:
        gdm_conf = f"[daemon]\nAutomaticLoginEnable=True\nAutomaticLogin={config.username}\n"
        cfg_cmds.append(
            [
                "arch-chroot",
                MOUNT_ROOT,
                "sh",
                "-c",
                f"mkdir -p /etc/gdm && printf %s {shlex.quote(gdm_conf)} > /etc/gdm/custom.conf",
            ]
        )

    steps.append(
        InstallStep(
            step_id="configure",
            title_uk="Облаштовуємо хатку (користувач, локаль, часовий пояс)",
            title_en="Furnishing lodge (user, locale, timezone)",
            commands=cfg_cmds,
        )
    )

    # 6. Copy Bobrinux branding, dconf defaults, CLI tools, sysctl tweaks
    brand_cmds: list[list[str]] = [
        ["sh", "-c", f"cp -a /usr/share/bobrinux {MOUNT_ROOT}/usr/share/ 2>/dev/null || true"],
        ["sh", "-c", f"cp -a /usr/share/backgrounds/bobrinux {MOUNT_ROOT}/usr/share/backgrounds/ 2>/dev/null || true"],
        ["sh", "-c", f"cp -a /etc/dconf/db/local.d/00-bobrinux {MOUNT_ROOT}/etc/dconf/db/local.d/ 2>/dev/null || true"],
        ["sh", "-c", f"cp -a /etc/dconf/profile/user {MOUNT_ROOT}/etc/dconf/profile/ 2>/dev/null || true"],
        ["sh", "-c", f"cp -a /etc/sysctl.d/99-bobrinux-gaming.conf {MOUNT_ROOT}/etc/sysctl.d/ 2>/dev/null || true"],
        ["sh", "-c", f"cp -a /etc/systemd/zram-generator.conf {MOUNT_ROOT}/etc/systemd/ 2>/dev/null || true"],
        ["arch-chroot", MOUNT_ROOT, "dconf", "update"],
    ]
    if config.pack_beaver_extras:
        for tool in ("gnaw", "lodge", "dam-check", "bobrinux-theme", "bobrinux-welcome"):
            brand_cmds.append(
                ["sh", "-c", f"install -m 755 /usr/local/bin/{tool} {MOUNT_ROOT}/usr/local/bin/{tool} 2>/dev/null || true"]
            )
    if config.filesystem == "btrfs" and config.enable_snapshots:
        brand_cmds.append(
            ["arch-chroot", MOUNT_ROOT, "sh", "-c", "snapper --no-dbus -c root create-config / 2>/dev/null || true"]
        )

    steps.append(
        InstallStep(
            step_id="branding",
            title_uk="Наводимо боброву красу (тема, dconf, інструменти)",
            title_en="Applying beaver branding (theme, dconf, tools)",
            commands=brand_cmds,
        )
    )

    # 7. Bootloader & services
    services = ["NetworkManager", "bluetooth", "gdm", "earlyoom", "ufw"]
    if config.pack_workshop_dev:
        services.append("docker")
    if config.pack_workshop_vm:
        services.append("libvirtd")
    if vm_vendor in ("kvm", "qemu"):
        services.append("qemu-guest-agent")
    elif vm_vendor == "oracle":
        services.append("vboxservice")
    elif vm_vendor == "vmware":
        services.append("vmtoolsd")

    boot_cmds: list[list[str]] = [
        ["arch-chroot", MOUNT_ROOT, "systemctl", "enable", *services],
    ]
    if uefi and config.bootloader == "systemd-boot":
        root_flags = f"root={root_dev}"
        if config.filesystem == "btrfs":
            root_flags += " rootflags=subvol=@"
        entry = (
            f"title Bobrinux (Timber Edition)\\n"
            f"linux /vmlinuz-{config.kernel}\\n"
            f"initrd /initramfs-{config.kernel}.img\\n"
            f"options {root_flags} rw quiet splash\\n"
        )
        boot_cmds.extend(
            [
                ["arch-chroot", MOUNT_ROOT, "bootctl", "install"],
                [
                    "arch-chroot",
                    MOUNT_ROOT,
                    "sh",
                    "-c",
                    "printf 'default bobrinux.conf\\ntimeout 3\\neditor no\\n' > /boot/loader/loader.conf",
                ],
                [
                    "arch-chroot",
                    MOUNT_ROOT,
                    "sh",
                    "-c",
                    f"printf '{entry}' > /boot/loader/entries/bobrinux.conf",
                ],
            ]
        )
    elif uefi:
        boot_cmds.extend(
            [
                [
                    "arch-chroot",
                    MOUNT_ROOT,
                    "grub-install",
                    "--target=x86_64-efi",
                    "--efi-directory=/boot",
                    "--bootloader-id=Bobrinux",
                ],
                ["arch-chroot", MOUNT_ROOT, "grub-mkconfig", "-o", "/boot/grub/grub.cfg"],
            ]
        )
    else:
        boot_cmds.extend(
            [
                [
                    "arch-chroot",
                    MOUNT_ROOT,
                    "grub-install",
                    "--target=i386-pc",
                    config.disk_path,
                ],
                ["arch-chroot", MOUNT_ROOT, "grub-mkconfig", "-o", "/boot/grub/grub.cfg"],
            ]
        )

    boot_label = config.bootloader if uefi else "grub (BIOS)"
    steps.append(
        InstallStep(
            step_id="bootloader",
            title_uk=f"Встановлюємо завантажувач ({boot_label}) та сервіси",
            title_en=f"Installing bootloader ({boot_label}) and services",
            commands=boot_cmds,
        )
    )

    return steps


def format_plan_text(steps: list[InstallStep], lang: str = "uk") -> str:
    """Format an installation plan into a readable text transcript."""
    lines: list[str] = []
    for idx, step in enumerate(steps, start=1):
        lines.append(f"=== [{idx}/{len(steps)}] {step.title(lang)} ({step.step_id}) ===")
        for cmd in step.commands:
            lines.append("  $ " + shlex.join(cmd))
    return "\n".join(lines)


def execute_plan(
    config: InstallConfig,
    on_log: LogCallback | None = None,
    on_progress: ProgressCallback | None = None,
    dry_run_delay: float = 0.08,
) -> tuple[bool, str]:
    """Execute the install plan either in safe dry-run mode or real mode."""
    steps = build_install_plan(config)
    total = len(steps)
    log_fn = on_log or (lambda _msg: None)
    prog_fn = on_progress or (lambda _p, _t: None)

    for idx, step in enumerate(steps):
        title = step.title(config.language)
        prog_fn(idx / total, title)
        log_fn(f"\n🦫 [{idx + 1}/{total}] {title}")
        for cmd in step.commands:
            rendered = shlex.join(cmd)
            if config.dry_run:
                log_fn(f"  [DRY-RUN] $ {rendered}")
                if dry_run_delay > 0:
                    time.sleep(dry_run_delay)
            else:
                log_fn(f"  $ {rendered}")
                stdin_data: str | None = None
                if cmd[:2] == ["cryptsetup", "luksFormat"] or cmd[:2] == ["cryptsetup", "open"]:
                    stdin_data = config.luks_password
                proc = subprocess.run(cmd, input=stdin_data, capture_output=True, text=True)
                if proc.stdout:
                    log_fn(proc.stdout.rstrip())
                if proc.returncode != 0:
                    err = proc.stderr.strip() or f"Command failed with exit code {proc.returncode}"
                    log_fn(f"  ❌ {err}")
                    return False, err

        if step.step_id == "configure" and config.password:
            if config.dry_run:
                log_fn(f"  [DRY-RUN] $ arch-chroot {MOUNT_ROOT} chpasswd (stdin: {config.username}:***)")
            else:
                log_fn(f"  $ arch-chroot {MOUNT_ROOT} chpasswd (stdin: <hidden>)")
                pw_proc = subprocess.run(
                    ["arch-chroot", MOUNT_ROOT, "chpasswd"],
                    input=f"{config.username}:{config.password}\n",
                    capture_output=True,
                    text=True,
                )
                if pw_proc.returncode != 0:
                    err = pw_proc.stderr.strip() or "Failed to set user password"
                    log_fn(f"  ❌ {err}")
                    return False, err

    prog_fn(1.0, "Done!")
    return True, ""
