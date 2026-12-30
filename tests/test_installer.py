"""Unit tests for Bobrinux DamBuilder installer backend, validation, and i18n."""

from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "installer"))

from bobrinux_installer.backend import build_install_plan, execute_plan, format_plan_text, partition_paths
from bobrinux_installer.disks import parse_lsblk_json
from bobrinux_installer.i18n import STRINGS, tr
from bobrinux_installer.models import DiskInfo, InstallConfig
from bobrinux_installer.packages import resolve_packages


def test_partition_paths_nvme_and_sata() -> None:
    assert partition_paths("/dev/nvme0n1") == ("/dev/nvme0n1p1", "/dev/nvme0n1p2")
    assert partition_paths("/dev/mmcblk0") == ("/dev/mmcblk0p1", "/dev/mmcblk0p2")
    assert partition_paths("/dev/sda") == ("/dev/sda1", "/dev/sda2")
    assert partition_paths("/dev/vda") == ("/dev/vda1", "/dev/vda2")


def test_parse_lsblk_json_filters_small_and_non_disks() -> None:
    sample = """
    {
      "blockdevices": [
        {"name": "loop0", "path": "/dev/loop0", "size": 2147483648, "model": null, "tran": null, "type": "loop", "rm": false},
        {"name": "sda", "path": "/dev/sda", "size": 2000000000, "model": "Tiny USB", "tran": "usb", "type": "disk", "rm": true},
        {"name": "nvme0n1", "path": "/dev/nvme0n1", "size": 512110190592, "model": "Beaver NVMe", "tran": "nvme", "type": "disk", "rm": false}
      ]
    }
    """
    disks = parse_lsblk_json(sample)
    assert len(disks) == 1
    assert disks[0].path == "/dev/nvme0n1"
    assert disks[0].model == "Beaver NVMe"
    assert disks[0].transport == "nvme"


def test_validation_user_and_disk() -> None:
    cfg = InstallConfig(
        dry_run=False,
        full_name="Bobrik",
        username="InvalidUser!",
        hostname="-bad-",
        password="123",
        password_confirm="456",
        filesystem="ext4",
        enable_snapshots=True,
        encrypt_luks=True,
        luks_password="abc",
    )
    errs = cfg.validate_all(available_disks=[DiskInfo("/dev/sda", "sda", 100 * 1024**3, "Test")])
    assert "username_invalid" in errs
    assert "hostname_invalid" in errs
    assert "password_too_short" in errs
    assert "password_mismatch" in errs
    assert "disk_not_found" in errs
    assert "snapshots_require_btrfs" in errs
    assert "luks_password_too_short" in errs


def test_resolve_packages_deduplicates_and_respects_flags() -> None:
    cfg = InstallConfig(
        kernel="linux-zen",
        gpu_vendor="amd",
        pack_gaming=True,
        pack_daily=True,
        pack_workshop_dev=True,
        pack_workshop_creative=True,
        pack_workshop_vm=True,
    )
    pkgs = resolve_packages(cfg)
    assert len(pkgs) == len(set(pkgs)), "Packages must be deduplicated"
    for expected in ("linux-zen", "linux-zen-headers", "steam", "mangohud", "vulkan-radeon", "firefox", "blender", "qemu-full"):
        assert expected in pkgs

    minimal = InstallConfig(
        kernel="linux-lts",
        gpu_vendor="intel",
        bootloader="grub",
        encrypt_luks=True,
        pack_gaming=False,
        pack_daily=False,
        pack_workshop_dev=False,
        pack_workshop_creative=False,
        pack_workshop_vm=False,
    )
    mpkgs = resolve_packages(minimal)
    assert "linux-lts" in mpkgs
    assert "grub" in mpkgs
    assert "cryptsetup" in mpkgs
    assert "vulkan-intel" in mpkgs
    assert "steam" not in mpkgs
    assert "blender" not in mpkgs


def test_build_install_plan_btrfs_luks_and_systemd_boot() -> None:
    cfg = InstallConfig(
        disk_path="/dev/nvme0n1",
        filesystem="btrfs",
        encrypt_luks=True,
        bootloader="systemd-boot",
        kernel="linux-zen",
    )
    steps = build_install_plan(cfg, uefi=True)
    ids = [s.step_id for s in steps]
    assert ids == ["partition", "luks", "filesystems", "pacstrap", "configure", "branding", "bootloader"]
    text = format_plan_text(steps, lang="uk")
    assert "subvolume" in text
    assert "cryptsetup" in text
    assert "bootctl" in text


def test_build_install_plan_legacy_bios_grub() -> None:
    cfg = InstallConfig(
        disk_path="/dev/sda",
        filesystem="ext4",
        encrypt_luks=False,
        bootloader="grub",
        kernel="linux-zen",
        gpu_vendor="virtual",
    )
    steps = build_install_plan(cfg, uefi=False)
    text = format_plan_text(steps, lang="uk")
    assert "1:ef02" in text
    assert "grub-install --target=i386-pc /dev/sda" in text
    assert "mkfs.fat" not in text


def test_execute_plan_dry_run_hides_password() -> None:
    cfg = InstallConfig(dry_run=True, password="supersecretpassword", password_confirm="supersecretpassword")
    logs: list[str] = []
    progress: list[float] = []
    ok, err = execute_plan(cfg, on_log=logs.append, on_progress=lambda p, _t: progress.append(p), dry_run_delay=0.0)
    assert ok is True
    assert err == ""
    assert progress[-1] == 1.0
    joined = "\n".join(logs)
    assert "supersecretpassword" not in joined
    assert "[DRY-RUN]" in joined


def test_i18n_completeness() -> None:
    for key, mapping in STRINGS.items():
        assert "uk" in mapping and mapping["uk"].strip(), f"Missing uk translation for {key}"
        assert "en" in mapping and mapping["en"].strip(), f"Missing en translation for {key}"
        assert tr(key, "uk") == mapping["uk"]
        assert tr(key, "en") == mapping["en"]
