"""Bilingual UI strings (Ukrainian & English) for Bobrinux DamBuilder."""

from __future__ import annotations

from .models import LanguageCode

STRINGS: dict[str, dict[LanguageCode, str]] = {
    "app_title": {"uk": "Bobrinux DamBuilder", "en": "Bobrinux DamBuilder"},
    "app_subtitle": {"uk": "Графічний інсталятор • Timber Edition", "en": "GUI Installer • Timber Edition"},
    "btn_back": {"uk": "Назад", "en": "Back"},
    "btn_next": {"uk": "Далі", "en": "Next"},
    "btn_install": {"uk": "Збудувати греблю (Встановити)", "en": "Build Dam (Install)"},
    "btn_try_live": {"uk": "Спробувати Live-режим", "en": "Try Live Mode"},
    "btn_reboot": {"uk": "Перезавантажити", "en": "Reboot"},
    "btn_close": {"uk": "Закрити", "en": "Close"},
    "welcome_title": {"uk": "Вітаємо у Bobrinux", "en": "Welcome to Bobrinux"},
    "welcome_desc": {
        "uk": "Кастомний Arch Linux з GNOME, ядром linux-zen, геймінг-стеком та бобровим стилем.\n«Будуй свою греблю — керуй річкою!»",
        "en": "Custom Arch Linux with GNOME, linux-zen kernel, gaming stack, and beaver style.\n“Build your dam, rule the river!”",
    },
    "welcome_badge": {"uk": "Arch + GNOME + linux-zen", "en": "Arch + GNOME + linux-zen"},
    "locale_title": {"uk": "Регіон і клавіатура", "en": "Region & Keyboard"},
    "locale_desc": {
        "uk": "Налаштуйте часовий пояс, системну мову та розкладки клавіатури.",
        "en": "Configure your timezone, system locale, and keyboard layouts.",
    },
    "lbl_timezone": {"uk": "Часовий пояс", "en": "Timezone"},
    "lbl_locale": {"uk": "Системна локаль", "en": "System locale"},
    "lbl_keymaps": {"uk": "Розкладки клавіатури", "en": "Keyboard layouts"},
    "disk_title": {"uk": "Диск і файлова система", "en": "Disk & Filesystem"},
    "disk_desc": {
        "uk": "Оберіть диск для встановлення Bobrinux та параметри файлової системи.",
        "en": "Select the target drive and filesystem layout for Bobrinux.",
    },
    "lbl_disk": {"uk": "Цільовий диск", "en": "Target disk"},
    "lbl_fs": {"uk": "Файлова система", "en": "Filesystem"},
    "lbl_kernel": {"uk": "Ядро Linux", "en": "Linux kernel"},
    "lbl_bootloader": {"uk": "Завантажувач", "en": "Bootloader"},
    "lbl_snapshots": {"uk": "Автоматичні знімки Snapper (lodge)", "en": "Automatic Snapper snapshots (lodge)"},
    "lbl_luks": {"uk": "Шифрування диска (LUKS2)", "en": "Disk encryption (LUKS2)"},
    "lbl_luks_pass": {"uk": "Пароль шифрування", "en": "Encryption passphrase"},
    "user_title": {"uk": "Користувач і хатка", "en": "User & Lodge"},
    "user_desc": {
        "uk": "Створіть обліковий запис адміністратора та назву комп'ютера.",
        "en": "Create your administrator account and computer hostname.",
    },
    "lbl_fullname": {"uk": "Повне ім'я", "en": "Full name"},
    "lbl_username": {"uk": "Логін (username)", "en": "Username"},
    "lbl_hostname": {"uk": "Назва комп'ютера (hostname)", "en": "Hostname"},
    "lbl_password": {"uk": "Пароль", "en": "Password"},
    "lbl_password_confirm": {"uk": "Підтвердження пароля", "en": "Confirm password"},
    "lbl_autologin": {"uk": "Автоматичний вхід у GNOME", "en": "Automatic login to GNOME"},
    "packs_title": {"uk": "Пакети бобра", "en": "Beaver Packs"},
    "packs_desc": {
        "uk": "Оберіть готові набори для геймінгу, щоденної роботи та майстерні.",
        "en": "Choose ready-made bundles for gaming, daily work, and tinkering.",
    },
    "pack_gaming_title": {"uk": "Геймерська гребля", "en": "Gaming Dam"},
    "pack_gaming_sub": {
        "uk": "Steam, Lutris, GameMode, MangoHud, Gamescope, Wine-Staging, Vulkan",
        "en": "Steam, Lutris, GameMode, MangoHud, Gamescope, Wine-Staging, Vulkan",
    },
    "pack_daily_title": {"uk": "Щоденна хатка", "en": "Daily Lodge"},
    "pack_daily_sub": {
        "uk": "Firefox, LibreOffice, KeePassXC, Flatpak, mpv, архіватори",
        "en": "Firefox, LibreOffice, KeePassXC, Flatpak, mpv, archive tools",
    },
    "pack_dev_title": {"uk": "Майстерня: розробка", "en": "Workshop: Dev & Ops"},
    "pack_dev_sub": {
        "uk": "Neovim, Git, Docker, Podman, Distrobox, Node, Go, Rust, Clang, btop",
        "en": "Neovim, Git, Docker, Podman, Distrobox, Node, Go, Rust, Clang, btop",
    },
    "pack_creative_title": {"uk": "Майстерня: творчість", "en": "Workshop: Creative"},
    "pack_creative_sub": {
        "uk": "GIMP, Inkscape, Blender, OBS Studio",
        "en": "GIMP, Inkscape, Blender, OBS Studio",
    },
    "pack_vm_title": {"uk": "Майстерня: VM і мережі", "en": "Workshop: VMs & Net"},
    "pack_vm_sub": {
        "uk": "QEMU/KVM, virt-manager, libvirt, Wireshark CLI, Nmap",
        "en": "QEMU/KVM, virt-manager, libvirt, Wireshark CLI, Nmap",
    },
    "pack_extras_title": {"uk": "Боброві фішки", "en": "Beaver Extras"},
    "pack_extras_sub": {
        "uk": "CLI gnaw, lodge, dam-check, bobrinux-theme, Starship, fastfetch",
        "en": "CLI gnaw, lodge, dam-check, bobrinux-theme, Starship, fastfetch",
    },
    "lbl_gpu": {"uk": "Відеокарта / драйвери", "en": "GPU / Drivers"},
    "review_title": {"uk": "Перевірка плану греблі", "en": "Review Dam Plan"},
    "review_desc": {
        "uk": "Перевірте обрані налаштування перед початком встановлення.",
        "en": "Review your selections before starting the installation.",
    },
    "lbl_dry_run": {"uk": "Безпечна симуляція (Dry-Run)", "en": "Safe simulation (Dry-Run)"},
    "lbl_dry_run_sub": {
        "uk": "Не змінює диск — показує повний план команд у журналі",
        "en": "Leaves disks untouched — streams the full command plan",
    },
    "installing_title": {"uk": "Будуємо греблю Bobrinux…", "en": "Building Bobrinux dam…"},
    "installing_logs": {"uk": "Показати журнал команд", "en": "Show command log"},
    "done_title": {"uk": "Гребля успішно збудована!", "en": "Dam built successfully!"},
    "done_desc_real": {
        "uk": "Bobrinux встановлено. Вийміть флешку та перезавантажте комп'ютер.",
        "en": "Bobrinux is installed. Remove the USB drive and reboot your computer.",
    },
    "done_desc_dry": {
        "uk": "Симуляцію завершено без змін на диску. План встановлення перевірено!",
        "en": "Dry-run completed without touching disks. Installation plan verified!",
    },
    "err_full_name_empty": {"uk": "Вкажіть повне ім'я.", "en": "Please enter a full name."},
    "err_username_invalid": {
        "uk": "Логін має починатися з малої літери/підкреслення (a-z, 0-9, -, _).",
        "en": "Username must start with lowercase letter/_ (a-z, 0-9, -, _).",
    },
    "err_hostname_invalid": {
        "uk": "Некоректна назва комп'ютера.",
        "en": "Invalid hostname.",
    },
    "err_password_too_short": {
        "uk": "Пароль має містити щонайменше 4 символи.",
        "en": "Password must be at least 4 characters.",
    },
    "err_password_mismatch": {"uk": "Паролі не збігаються.", "en": "Passwords do not match."},
    "err_disk_invalid": {"uk": "Некоректний шлях до диска.", "en": "Invalid disk path."},
    "err_disk_not_found": {"uk": "Обраний диск не знайдено.", "en": "Selected disk not found."},
    "err_luks_password_too_short": {
        "uk": "Пароль шифрування має бути не коротшим за 6 символів.",
        "en": "LUKS passphrase must be at least 6 characters.",
    },
    "err_snapshots_require_btrfs": {
        "uk": "Знімки Snapper доступні лише для BTRFS.",
        "en": "Snapper snapshots require BTRFS.",
    },
}


def tr(key: str, lang: LanguageCode = "uk") -> str:
    entry = STRINGS.get(key)
    if not entry:
        return key
    return entry.get(lang) or entry.get("en") or key
