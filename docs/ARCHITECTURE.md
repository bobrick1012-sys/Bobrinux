# Архітектура Bobrinux

Bobrinux — повністю кастомний дистрибутив на базі **Arch Linux**, побудований як чистий та відтворюваний профіль `archiso` з власним графічним інсталятором **DamBuilder** (GTK4 + Libadwaita).

## Структура репозиторію

```text
Bobrinux/
├── archiso/                 # Повний профіль mkarchiso для збірки Live/Install ISO
│   ├── profiledef.sh        # Метадані ISO, стиснення zstd, права файлів
│   ├── pacman.conf          # core, extra, multilib + ParallelDownloads + ILoveCandy
│   ├── packages.x86_64      # Список пакетів Live ISO (GNOME, linux-zen, PipeWire, tools)
│   ├── efiboot/             # UEFI systemd-boot конфіги
│   ├── grub/                # GRUB та loopback.cfg (підтримка Ventoy)
│   ├── syslinux/            # BIOS / PXE меню
│   └── airootfs/            # Оверлей кореневої ФС (dconf, sysctl, skel, artwork, hooks)
├── installer/               # Власний GUI-інсталятор DamBuilder (Python + GTK4/Libadwaita)
│   └── bobrinux_installer/
│       ├── app.py           # 8-кроковий візард з підтримкою UA/EN
│       ├── backend.py       # Генератор команд (GPT, LUKS2, BTRFS, pacstrap, chroot, boot)
│       ├── disks.py         # Пошук дисків через lsblk -J (+ demo fallback)
│       ├── packages.py      # Пакети бобра (Gaming, Daily, Dev, Creative, VM, GPU)
│       ├── models.py        # Моделі даних та валідація
│       └── i18n.py          # Повна двомовна локалізація (uk/en)
├── tools/                   # Фірмові CLI/GUI утиліти у бобровому стилі
│   ├── gnaw                 # Пакетний менеджер (pacman + AUR + Flatpak)
│   ├── lodge                # Знімки BTRFS/Snapper
│   ├── dam-check            # Діагностика системи та геймінгу
│   ├── bobrinux-theme       # Перемикач тем Dark/Light
│   └── bobrinux-welcome     # Вітальний хаб GTK4/Libadwaita
├── branding/                # Оригінальні шпалери, SVG/PNG логотип, Plymouth, Starship, fastfetch
├── scripts/                 # build-iso.sh, test-qemu.sh, validate-repo.sh
├── tests/                   # pytest-тести для інсталятора
└── .github/workflows/       # CI перевірки та автозбірка ISO у контейнері archlinux:latest
```

## Безпека інсталятора

За замовчуванням `DamBuilder` підтримує **Dry-Run (симуляцію)**: ви можете безпечно відкрити інтерфейс, пройти всі кроки, перевірити повний список команд (`--print-plan`) і не змінити жодного байта на диску. Реальне встановлення вимагає явного прапорця `--real-install` та прав `root` (через `pkexec`).

Паролі користувача та LUKS2 ніколи не передаються через аргументи командного рядка та не потрапляють у логи — вони передаються виключно через `stdin`.
