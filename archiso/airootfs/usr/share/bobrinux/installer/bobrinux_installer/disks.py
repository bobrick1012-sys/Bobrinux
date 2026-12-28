"""Disk discovery using lsblk -J with safe mock fallback for previews."""

from __future__ import annotations

import json
import subprocess
from typing import Any

from .models import DiskInfo

MOCK_DISKS: list[DiskInfo] = [
    DiskInfo(
        path="/dev/nvme0n1",
        name="nvme0n1",
        size_bytes=1024 * 1024 ** 3,
        model="BeaverNVMe Pro 1TB",
        transport="nvme",
        is_mock=True,
    ),
    DiskInfo(
        path="/dev/sda",
        name="sda",
        size_bytes=512 * 1024 ** 3,
        model="TimberSSD SATA 512GB",
        transport="sata",
        is_mock=True,
    ),
]


def parse_lsblk_json(payload: str) -> list[DiskInfo]:
    """Parse JSON output of `lsblk -J -b -d -o NAME,PATH,SIZE,MODEL,TRAN,TYPE,RM`."""
    data: dict[str, Any] = json.loads(payload)
    disks: list[DiskInfo] = []
    for dev in data.get("blockdevices", []):
        if dev.get("type") != "disk":
            continue
        size = int(dev.get("size") or 0)
        if size < 8 * 1024 ** 3:
            # Skip tiny loop/ISO/boot devices
            continue
        path = str(dev.get("path") or f"/dev/{dev.get('name', '')}")
        name = str(dev.get("name") or path.split("/")[-1])
        model = str(dev.get("model") or "Unknown Drive").strip()
        tran = str(dev.get("tran") or "unknown")
        disks.append(DiskInfo(path=path, name=name, size_bytes=size, model=model, transport=tran))
    return disks


def discover_disks(allow_mock: bool = True) -> list[DiskInfo]:
    """Discover installable block devices via lsblk; optionally fall back to demo disks."""
    try:
        proc = subprocess.run(
            ["lsblk", "-J", "-b", "-d", "-o", "NAME,PATH,SIZE,MODEL,TRAN,TYPE,RM"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        )
        disks = parse_lsblk_json(proc.stdout)
        if disks:
            return disks
    except (FileNotFoundError, subprocess.SubprocessError, ValueError, OSError):
        pass

    return list(MOCK_DISKS) if allow_mock else []
