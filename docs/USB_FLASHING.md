# Як записати Bobrinux на флешку (Ventoy / Rufus)

Потрібен лише **1 файл** — **`bobrinux-<версія>-x86_64.iso`** зі сторінки [Releases](https://github.com/bobrick1012-sys/Bobrinux/releases/latest).

## Спосіб 1: Ventoy (найпростіше, рекомендовано)

1. Встановіть [Ventoy](https://www.ventoy.net/) на флешку (від 8 ГБ).
2. Просто **скопіюйте файл `bobrinux-*-x86_64.iso`** у корінь флешки — як звичайний файл.
3. Перезавантажте ПК, оберіть флешку в Boot Menu (`F12` / `F8` / `Esc`) → **Bobrinux**.

> Bobrinux має вбудований `grub/loopback.cfg` та хук `archiso_loop_mnt` для коректної роботи з Ventoy.

## Спосіб 2: Rufus (Windows)

1. Запустіть [Rufus](https://rufus.ie/) і оберіть вашу флешку (від 8 ГБ).
2. Натисніть **«ВИБРАТИ»** → вкажіть `bobrinux-*-x86_64.iso`.
3. Натисніть **«СТАРТ»**.
4. Коли Rufus запитає режим запису — оберіть **«Записати в режимі DD-образу» (DD Image mode)**.
5. Дочекайтесь завершення та завантажтесь із флешки.

## Спосіб 3: balenaEtcher або `dd` (Linux / macOS)

- **balenaEtcher**: оберіть ISO → оберіть флешку → **Flash**.
- **Термінал (`dd`)**:
  ```bash
  sudo dd bs=4M if=bobrinux-*-x86_64.iso of=/dev/sdX status=progress oflag=sync
  ```
  *(замініть `/dev/sdX` на вашу флешку — не розділ `/dev/sdX1`!)*

## Після завантаження

- Live-сесія **GNOME** увійде автоматично під користувачем `beaver` (без пароля).
- На робочому столі одразу запуститься графічний інсталятор **Bobrinux DamBuilder** — оберіть диск, «Пакети бобра» (геймінг, щоденна робота, майстерня) та встановіть систему.
- Якщо екран поводиться дивно на старій/NVIDIA відеокарті — у меню завантаження оберіть **`Bobrinux (Safe Graphics / nomodeset)`**.
