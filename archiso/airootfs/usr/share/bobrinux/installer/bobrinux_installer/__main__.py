"""CLI entrypoint for Bobrinux DamBuilder."""

from __future__ import annotations

import argparse
import os
import sys

from .backend import build_install_plan, format_plan_text
from .models import InstallConfig


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bobrinux DamBuilder GUI Installer")
    parser.add_argument("--lang", choices=("uk", "en"), default="uk", help="Interface language")
    parser.add_argument("--real-install", action="store_true", help="Disable dry-run mode (requires root)")
    parser.add_argument("--print-plan", action="store_true", help="Print the installation plan and exit")
    parser.add_argument("--disk", default="/dev/nvme0n1", help="Target disk path for --print-plan")
    parser.add_argument("--fs", choices=("btrfs", "ext4"), default="btrfs", help="Root filesystem")
    parser.add_argument("--kernel", choices=("linux-zen", "linux", "linux-lts"), default="linux-zen")
    parser.add_argument("--bootloader", choices=("systemd-boot", "grub"), default="systemd-boot")
    parser.add_argument("--luks", action="store_true", help="Include LUKS2 encryption in plan")
    parser.add_argument("--no-gaming", action="store_true", help="Exclude Gaming Pack")
    parser.add_argument("--creative", action="store_true", help="Include Creative Workshop Pack")
    parser.add_argument("--vm", action="store_true", help="Include VM & Networking Pack")
    args = parser.parse_args(argv)

    config = InstallConfig(
        language=args.lang,
        disk_path=args.disk,
        filesystem=args.fs,
        kernel=args.kernel,
        bootloader=args.bootloader,
        encrypt_luks=args.luks,
        enable_snapshots=(args.fs == "btrfs"),
        pack_gaming=not args.no_gaming,
        pack_workshop_creative=args.creative,
        pack_workshop_vm=args.vm,
        dry_run=not args.real_install,
    )

    if args.print_plan:
        steps = build_install_plan(config)
        print(format_plan_text(steps, lang=config.language))
        return 0

    if args.real_install and os.geteuid() != 0:
        print("Error: --real-install requires root privileges (use pkexec or sudo).", file=sys.stderr)
        return 1

    from .app import DamBuilderApp

    app = DamBuilderApp(config)
    return app.run([])


if __name__ == "__main__":
    raise SystemExit(main())
