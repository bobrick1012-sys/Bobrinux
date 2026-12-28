# Геймінг та «не зовсім щоденна» робота в Bobrinux

## Геймінг-стек (`Геймерська гребля`)

- **Ядро `linux-zen`** — нижча затримка планувальника та оптимізація для ігор і десктопу.
- **PipeWire + WirePlumber** — сучасний звук з низькою затримкою.
- **`multilib` увімкнено з коробки** — 32-бітні Vulkan/Mesa/GameMode/MangoHud бібліотеки для Steam та Wine/Proton.
- **Системні твіки (`99-bobrinux-gaming.conf`)**:
  - `vm.max_map_count = 2147483642` (для вимогливих ігор Proton/Wine)
  - `kernel.split_lock_mitigate = 0` (кращий frame pacing)
  - Оптимізовані мережеві буфери та `tcp_fastopen = 3`
  - `zram` зі стисненням `zstd` + `earlyoom`
- **MangoHud у бобровій палітрі**: натисніть `Shift_R + F12` у грі для оверлею FPS/температур.
- **VRR (Adaptive Sync) та дробове масштабування** увімкнено в Mutter/GNOME.

## Перевірка готовності

```bash
dam-check
```

## Майстерня бобра (`Workshop Packs`)

Під час встановлення в **DamBuilder** можна окремо увімкнути:
1. **Dev & Ops**: `neovim`, `git`, `tmux`, `docker`, `podman`, `distrobox`, `go`, `rustup`, `nodejs`, `clang`, `cmake`, `btop`, `starship`.
2. **Creative**: `gimp`, `inkscape`, `blender`, `obs-studio`.
3. **VMs & Net**: `qemu-full`, `libvirt`, `virt-manager`, `wireshark-cli`, `nmap`.

А перед кожним сміливим експериментом робіть знімок:

```bash
lodge save "перед новим експериментом"
```
