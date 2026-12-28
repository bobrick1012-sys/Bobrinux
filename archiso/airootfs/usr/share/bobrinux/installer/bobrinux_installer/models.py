"""Data models and validation rules for Bobrinux DamBuilder."""

from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Literal

FilesystemType = Literal["btrfs", "ext4"]
KernelType = Literal["linux-zen", "linux", "linux-lts"]
BootloaderType = Literal["systemd-boot", "grub"]
GpuVendor = Literal["auto", "amd", "intel", "nvidia", "virtual"]
LanguageCode = Literal["uk", "en"]

USERNAME_RE = re.compile(r"^[a-z_][a-z0-9_-]{0,31}$")
HOSTNAME_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9-]{0,62}$")


@dataclass(frozen=True)
class DiskInfo:
    path: str
    name: str
    size_bytes: int
    model: str
    transport: str = "unknown"
    is_mock: bool = False

    @property
    def size_human(self) -> str:
        gib = self.size_bytes / (1024 ** 3)
        if gib >= 1024:
            return f"{gib / 1024:.2f} TiB"
        return f"{gib:.1f} GiB"

    @property
    def label(self) -> str:
        tag = " [DEMO]" if self.is_mock else ""
        return f"{self.path} — {self.size_human} ({self.model}){tag}"


@dataclass
class InstallConfig:
    # Localization
    language: LanguageCode = "uk"
    timezone: str = "Europe/Kyiv"
    locale: str = "uk_UA.UTF-8"
    keymaps: list[str] = field(default_factory=lambda: ["us", "ua"])

    # Disk & System
    disk_path: str = "/dev/nvme0n1"
    filesystem: FilesystemType = "btrfs"
    encrypt_luks: bool = False
    luks_password: str = ""
    swap_zram_mb: int = 8192
    kernel: KernelType = "linux-zen"
    bootloader: BootloaderType = "systemd-boot"
    enable_snapshots: bool = True

    # User account
    full_name: str = "Bobrik"
    username: str = "bobrik"
    hostname: str = "bobrinux-lodge"
    password: str = ""
    password_confirm: str = ""
    autologin: bool = False

    # Beaver Packs
    pack_gaming: bool = True
    pack_daily: bool = True
    pack_workshop_dev: bool = True
    pack_workshop_creative: bool = False
    pack_workshop_vm: bool = False
    pack_beaver_extras: bool = True
    gpu_vendor: GpuVendor = "auto"

    # Execution safety
    dry_run: bool = True

    def validate_user(self) -> list[str]:
        errors: list[str] = []
        if not self.full_name.strip():
            errors.append("full_name_empty")
        if not USERNAME_RE.match(self.username):
            errors.append("username_invalid")
        if not HOSTNAME_RE.match(self.hostname):
            errors.append("hostname_invalid")
        if not self.dry_run:
            if len(self.password) < 4:
                errors.append("password_too_short")
            if self.password != self.password_confirm:
                errors.append("password_mismatch")
        elif self.password and self.password != self.password_confirm:
            errors.append("password_mismatch")
        return errors

    def validate_disk(self, available_disks: list[DiskInfo] | None = None) -> list[str]:
        errors: list[str] = []
        if not self.disk_path.startswith("/dev/"):
            errors.append("disk_invalid")
        if available_disks is not None and not self.dry_run:
            known = {d.path for d in available_disks if not d.is_mock}
            if self.disk_path not in known:
                errors.append("disk_not_found")
        if self.encrypt_luks and not self.dry_run and len(self.luks_password) < 6:
            errors.append("luks_password_too_short")
        if self.filesystem != "btrfs" and self.enable_snapshots:
            # Snapper requires btrfs
            errors.append("snapshots_require_btrfs")
        return errors

    def validate_all(self, available_disks: list[DiskInfo] | None = None) -> list[str]:
        return self.validate_disk(available_disks) + self.validate_user()


@dataclass(frozen=True)
class InstallStep:
    step_id: str
    title_uk: str
    title_en: str
    commands: list[list[str]]
    description_uk: str = ""
    description_en: str = ""

    def title(self, lang: LanguageCode = "uk") -> str:
        return self.title_uk if lang == "uk" else self.title_en
