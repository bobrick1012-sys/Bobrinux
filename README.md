<div align="center">
  <img src="branding/artwork/bobrinux-256.png" width="140" alt="Bobrinux Logo" />

  <h1>Bobrinux — Timber Edition 🦫</h1>
  <p><strong>«Будуй свою греблю — керуй річкою!»</strong></p>
  <p>
    Повністю кастомний дистрибутив на базі <strong>Arch Linux</strong> з <strong>GNOME</strong>,
    ядром <code>linux-zen</code>, готовим геймінг-стеком, власним графічним інсталятором
    <strong>DamBuilder</strong> та затишним бобровим стилем.
  </p>

  <p>
    <a href="https://github.com/bobrick1012-sys/Bobrinux/actions/workflows/ci.yml">
      <img src="https://github.com/bobrick1012-sys/Bobrinux/actions/workflows/ci.yml/badge.svg" alt="CI" />
    </a>
    <img src="https://img.shields.io/badge/base-Arch%20Linux-3a8f8f?style=flat" alt="Arch Linux" />
    <img src="https://img.shields.io/badge/desktop-GNOME-d98a3c?style=flat" alt="GNOME" />
    <img src="https://img.shields.io/badge/kernel-linux--zen-6ca06e?style=flat" alt="linux-zen" />
    <img src="https://img.shields.io/badge/license-MIT-e8b068?style=flat" alt="MIT License" />
  </p>

  <p>
    <a href="https://github.com/bobrick1012-sys/Bobrinux/releases/latest">
      <img src="https://img.shields.io/badge/📥%20Скачати%20ISO%20(Releases)-Ventoy%20%2F%20Rufus-d98a3c?style=for-the-badge" alt="Download Bobrinux ISO" />
    </a>
  </p>
</div>

> **Швидкий старт (1 файл):** скачай `bobrinux-*-x86_64.iso` зі сторінки [Releases](https://github.com/bobrick1012-sys/Bobrinux/releases/latest) → скопіюй на **Ventoy** або запиши через **Rufus (DD-режим)** → завантажся з флешки. Деталі: [docs/USB_FLASHING.md](docs/USB_FLASHING.md).

---

## Візуальний стиль («Timber Edition»)

Bobrinux поєднує теплі кольори дерева, бурштину та прохолодної гірської річки. До репозиторію входять оригінальні згенеровані шпалери (темна **«Вечірня гребля»** та світла **«Ранкова річка»**), PNG/SVG логотип і кастомний Plymouth-екран завантаження.

| Вечірня гребля (Dark) | Ранкова річка (Light) |
| :---: | :---: |
| ![Bobrinux Dark Wallpaper](branding/artwork/bobrinux-dark.jpg) | ![Bobrinux Light Wallpaper](branding/artwork/bobrinux-light.jpg) |

| Колір | HEX | Призначення |
| :--- | :--- | :--- |
| Espresso Bark | `#1c1410` | Основний темний фон |
| Cedar Wood | `#2a1f18` | Поверхні та картки |
| Amber Birch | `#d98a3c` | Головний бобровий акцент |
| River Teal | `#3a8f8f` | Вторинний акцент / геймінг |
| Forest Moss | `#6ca06e` | Статус «ОК» / успіх |
| Birch Bark | `#f3ece2` | Основний світлий текст |

---

## Можливості та «Пакети бобра»

1. **Геймерська гребля (`Gaming Dam`)**:
   - `linux-zen` + `multilib` з коробки
   - Steam, Lutris, GameMode, MangoHud (оверлей у бобровій палітрі, `Shift_R + F12`), Gamescope, Wine-Staging, Vulkan
   - Системні твіки (`vm.max_map_count = 2147483642`, `split_lock_mitigate = 0`, `zram` + `zstd`, `earlyoom`)
   - Підтримка VRR (Adaptive Sync) та дробового масштабування у GNOME/Mutter
2. **Щоденна хатка (`Daily Lodge`)**:
   - Чистий **GNOME** з українською (`uk_UA.UTF-8`) та англійською (`en_US.UTF-8`) локалями, перемиканням розкладок `Alt+Shift` (`us,ua`)
   - Firefox, LibreOffice, KeePassXC, Flatpak, mpv, PipeWire + WirePlumber
3. **Майстерня бобра («Трохи не щоденної роботи»)**:
   - **Dev & Ops**: Neovim, Git, tmux, Docker, Podman, Distrobox, Go, Rustup, Node.js, Clang, CMake, btop, Starship
   - **Creative**: GIMP, Inkscape, Blender, OBS Studio
   - **VMs & Net**: QEMU/KVM, virt-manager, libvirt, Wireshark CLI, Nmap

---

## Власний графічний інсталятор — DamBuilder

**DamBuilder** (`bobrinux-installer`) написаний на **Python + GTK4 + Libadwaita**, ідеально вписується у GNOME і має двомовний інтерфейс (**UA / EN**):

- 8 зрозумілих кроків: Вітання → Регіон і клавіатура → Диск і ФС → Користувач → Пакети бобра → Перевірка плану → Встановлення → Готово.
- Підтримка **GPT**, **LUKS2**, **BTRFS** (субтоми `@`, `@home`, `@log`, `@pkg`, `@snapshots` + `zstd` + Snapper) або **ext4**.
- Вибір ядра (`linux-zen`, `linux`, `linux-lts`), завантажувача (`systemd-boot` / `GRUB`) та GPU-драйверів (`Auto`, `AMD`, `Intel`, `NVIDIA`, `Virtual`).
- Безпечний режим **Dry-Run** за замовчуванням: показує повний план команд без змін на диску.

Швидкий перегляд плану встановлення прямо з терміналу:

```bash
PYTHONPATH=installer python3 -m bobrinux_installer --print-plan --luks --creative --vm
```

---

## Фірмові боброві утиліти

| Команда | Опис |
| :--- | :--- |
| `gnaw` | Пакетний помічник (pacman / `paru` / `yay` / Flatpak): `install`, `update`, `chew`, `status` |
| `lodge` | Знімки системи на базі BTRFS + Snapper: `save`, `list`, `rollback`, `status` |
| `dam-check` | Швидка діагностика геймінгу (ядро `linux-zen`, Vulkan, `vm.max_map_count`, `zram`, GPU, PipeWire) |
| `bobrinux-theme` | Перемикач тем GNOME: `dark`, `light`, `toggle` |
| `bobrinux-welcome` | Вітальний хаб першого запуску (GTK4/Libadwaita) |

---

## Збірка власного ISO

### Варіант 1: Локально (Arch Linux або Docker)

```bash
git clone https://github.com/bobrick1012-sys/Bobrinux.git
cd Bobrinux
./scripts/build-iso.sh
```

Готовий образ і контрольна сума з'являться в `out/bobrinux-*.iso` та `out/SHA256SUMS`.

Перевірка в QEMU (UEFI):

```bash
./scripts/test-qemu.sh
```

### Варіант 2: Автозбірка у GitHub Actions

Перейдіть у вкладку **Actions → Build Bobrinux ISO → Run workflow**, або створіть тег релізу:

```bash
git tag v0.1.0 && git push origin v0.1.0
```

Workflow автоматично збере ISO у контейнері `archlinux:latest` і прикріпить його разом із `SHA256SUMS` до артефактів / релізу.

---

## Перевірка та тести

```bash
bash scripts/validate-repo.sh
pytest -v
```

Детальніше про архітектуру та геймінг-оптимізації дивіться в [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) і [docs/GAMING.md](docs/GAMING.md).

## Ліцензія

[MIT](LICENSE)
