"""GTK4 + Libadwaita GUI wizard for Bobrinux DamBuilder."""

from __future__ import annotations

from pathlib import Path
import subprocess
import threading

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gdk, GLib, Gtk  # noqa: E402

from . import APP_ID, __version__
from .backend import (
    build_install_plan,
    detect_vm_vendor,
    execute_plan,
    format_plan_text,
    is_uefi_boot,
)
from .disks import discover_disks
from .i18n import tr
from .models import DiskInfo, InstallConfig, LanguageCode

PAGES = ("welcome", "locale", "disk", "user", "packs", "review", "installing", "done")


def _find_logo_path() -> Path | None:
    candidates = [
        Path("/usr/share/pixmaps/bobrinux.png"),
        Path("/usr/share/icons/hicolor/scalable/apps/bobrinux.svg"),
        Path(__file__).resolve().parents[2] / "branding" / "artwork" / "bobrinux-256.png",
        Path(__file__).resolve().parents[2] / "branding" / "artwork" / "bobrinux.svg",
    ]
    for path in candidates:
        if path.exists():
            return path
    return None


class DamBuilderWindow(Adw.ApplicationWindow):
    def __init__(self, app: Adw.Application, config: InstallConfig) -> None:
        super().__init__(application=app, title=tr("app_title", config.language))
        self.config = config
        self.lang: LanguageCode = config.language
        self.disks: list[DiskInfo] = discover_disks(allow_mock=config.dry_run)
        if self.disks:
            self.config.disk_path = self.disks[0].path
        if detect_vm_vendor() and self.config.gpu_vendor == "auto":
            self.config.gpu_vendor = "virtual"
        if not is_uefi_boot():
            self.config.bootloader = "grub"
        self.page_index = 0
        self._install_ok = True

        self.set_default_size(860, 620)
        self.add_css_class("dambuilder")
        self._load_css()

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.set_content(root)

        # Header Bar
        header = Adw.HeaderBar()
        header.add_css_class("dambuilder-header")
        title_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, valign=Gtk.Align.CENTER)
        title_lbl = Gtk.Label(label=f"🦫 Bobrinux DamBuilder v{__version__}")
        title_lbl.add_css_class("heading")
        subtitle_lbl = Gtk.Label(label=tr("app_subtitle", self.lang))
        subtitle_lbl.add_css_class("caption")
        title_box.append(title_lbl)
        title_box.append(subtitle_lbl)
        header.set_title_widget(title_box)

        self.lang_btn = Gtk.Button(label="EN" if self.lang == "uk" else "UA")
        self.lang_btn.connect("clicked", self._on_toggle_language)
        header.pack_end(self.lang_btn)
        root.append(header)

        # Step indicator dots
        self.dots_box = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=8,
            halign=Gtk.Align.CENTER,
            margin_top=14,
            margin_bottom=6,
        )
        self.dots: list[Gtk.Box] = []
        for _ in PAGES[:-2]:
            dot = Gtk.Box()
            dot.add_css_class("dambuilder-step-dot")
            self.dots.append(dot)
            self.dots_box.append(dot)
        root.append(self.dots_box)

        # Error banner
        self.banner = Adw.Banner()
        self.banner.set_revealed(False)
        root.append(self.banner)

        # Main stack
        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.stack.set_vexpand(True)
        root.append(self.stack)

        self._build_all_pages()

        # Footer navigation bar
        footer = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=12,
            margin_start=24,
            margin_end=24,
            margin_top=12,
            margin_bottom=18,
        )
        self.back_btn = Gtk.Button(label=tr("btn_back", self.lang))
        self.back_btn.connect("clicked", self._on_back)
        self.spacer = Gtk.Box(hexpand=True)
        self.next_btn = Gtk.Button(label=tr("btn_next", self.lang))
        self.next_btn.add_css_class("dambuilder-primary")
        self.next_btn.connect("clicked", self._on_next)
        footer.append(self.back_btn)
        footer.append(self.spacer)
        footer.append(self.next_btn)
        root.append(footer)

        self._update_nav_state()

    def _load_css(self) -> None:
        css_path = Path(__file__).parent / "style.css"
        if css_path.exists():
            provider = Gtk.CssProvider()
            provider.load_from_path(str(css_path))
            display = Gdk.Display.get_default()
            if display:
                Gtk.StyleContext.add_provider_for_display(
                    display, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
                )

    def _wrap_page(self, child: Gtk.Widget) -> Gtk.Widget:
        clamp = Adw.Clamp(maximum_size=680, tightening_threshold=560)
        clamp.set_margin_start(20)
        clamp.set_margin_end(20)
        clamp.set_margin_top(10)
        clamp.set_margin_bottom(10)
        clamp.set_child(child)
        scroller = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        scroller.set_child(clamp)
        return scroller

    def _build_all_pages(self) -> None:
        # Clear stack if rebuilding for language toggle
        while (child := self.stack.get_first_child()) is not None:
            self.stack.remove(child)

        self.stack.add_named(self._page_welcome(), "welcome")
        self.stack.add_named(self._page_locale(), "locale")
        self.stack.add_named(self._page_disk(), "disk")
        self.stack.add_named(self._page_user(), "user")
        self.stack.add_named(self._page_packs(), "packs")
        self.stack.add_named(self._page_review(), "review")
        self.stack.add_named(self._page_installing(), "installing")
        self.stack.add_named(self._page_done(), "done")
        self.stack.set_visible_child_name(PAGES[self.page_index])

    def _page_welcome(self) -> Gtk.Widget:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18, valign=Gtk.Align.CENTER, halign=Gtk.Align.CENTER)
        logo_path = _find_logo_path()
        if logo_path:
            pic = Gtk.Picture.new_for_filename(str(logo_path))
            pic.set_size_request(156, 156)
            pic.set_can_shrink(True)
            box.append(pic)

        badge = Gtk.Label(label=tr("welcome_badge", self.lang))
        badge.add_css_class("dambuilder-pill")
        box.append(badge)

        title = Gtk.Label(label=tr("welcome_title", self.lang))
        title.add_css_class("dambuilder-title")
        box.append(title)

        desc = Gtk.Label(label=tr("welcome_desc", self.lang), justify=Gtk.Justification.CENTER, wrap=True)
        desc.add_css_class("dambuilder-subtitle")
        box.append(desc)

        live_btn = Gtk.Button(label=tr("btn_try_live", self.lang))
        live_btn.connect("clicked", lambda _b: self.close())
        box.append(live_btn)
        return self._wrap_page(box)

    def _page_locale(self) -> Gtk.Widget:
        page = Adw.PreferencesPage()
        group = Adw.PreferencesGroup(title=tr("locale_title", self.lang), description=tr("locale_desc", self.lang))

        tz_options = ["Europe/Kyiv", "Europe/Warsaw", "Europe/Berlin", "Europe/London", "UTC", "America/New_York"]
        tz_row = Adw.ComboRow(title=tr("lbl_timezone", self.lang))
        tz_row.set_model(Gtk.StringList.new(tz_options))
        tz_row.set_selected(tz_options.index(self.config.timezone) if self.config.timezone in tz_options else 0)
        tz_row.connect("notify::selected", lambda r, _p: setattr(self.config, "timezone", tz_options[r.get_selected()]))
        group.add(tz_row)

        loc_options = ["uk_UA.UTF-8", "en_US.UTF-8"]
        loc_row = Adw.ComboRow(title=tr("lbl_locale", self.lang))
        loc_row.set_model(Gtk.StringList.new(loc_options))
        loc_row.set_selected(loc_options.index(self.config.locale) if self.config.locale in loc_options else 0)
        loc_row.connect("notify::selected", lambda r, _p: setattr(self.config, "locale", loc_options[r.get_selected()]))
        group.add(loc_row)

        km_row = Adw.EntryRow(title=tr("lbl_keymaps", self.lang))
        km_row.set_text(",".join(self.config.keymaps))
        km_row.connect(
            "changed",
            lambda r: setattr(self.config, "keymaps", [k.strip() for k in r.get_text().split(",") if k.strip()] or ["us"]),
        )
        group.add(km_row)

        page.add(group)
        return page

    def _page_disk(self) -> Gtk.Widget:
        page = Adw.PreferencesPage()
        group = Adw.PreferencesGroup(title=tr("disk_title", self.lang), description=tr("disk_desc", self.lang))

        disk_labels = [d.label for d in self.disks] or ["/dev/nvme0n1"]
        disk_paths = [d.path for d in self.disks] or ["/dev/nvme0n1"]
        disk_row = Adw.ComboRow(title=tr("lbl_disk", self.lang))
        disk_row.set_model(Gtk.StringList.new(disk_labels))
        disk_row.connect("notify::selected", lambda r, _p: setattr(self.config, "disk_path", disk_paths[r.get_selected()]))
        group.add(disk_row)

        fs_opts = ["btrfs", "ext4"]
        fs_row = Adw.ComboRow(title=tr("lbl_fs", self.lang))
        fs_row.set_model(Gtk.StringList.new(["BTRFS (zstd + subvolumes)", "EXT4"]))
        fs_row.set_selected(0 if self.config.filesystem == "btrfs" else 1)

        snap_row = Adw.SwitchRow(title=tr("lbl_snapshots", self.lang))
        snap_row.set_active(self.config.enable_snapshots and self.config.filesystem == "btrfs")
        snap_row.connect("notify::active", lambda r, _p: setattr(self.config, "enable_snapshots", r.get_active()))

        def _on_fs_changed(r: Adw.ComboRow, _p: object) -> None:
            chosen = fs_opts[r.get_selected()]
            self.config.filesystem = chosen  # type: ignore[assignment]
            if chosen != "btrfs":
                self.config.enable_snapshots = False
                snap_row.set_active(False)
                snap_row.set_sensitive(False)
            else:
                snap_row.set_sensitive(True)

        fs_row.connect("notify::selected", _on_fs_changed)
        group.add(fs_row)
        group.add(snap_row)

        k_opts = ["linux-zen", "linux", "linux-lts"]
        k_row = Adw.ComboRow(title=tr("lbl_kernel", self.lang))
        k_row.set_model(Gtk.StringList.new(["linux-zen (Gaming)", "linux (Standard)", "linux-lts (Long Term)"]))
        k_row.set_selected(k_opts.index(self.config.kernel))
        k_row.connect("notify::selected", lambda r, _p: setattr(self.config, "kernel", k_opts[r.get_selected()]))
        group.add(k_row)

        bl_opts = ["systemd-boot", "grub"]
        bl_row = Adw.ComboRow(title=tr("lbl_bootloader", self.lang))
        bl_row.set_model(Gtk.StringList.new(["systemd-boot (UEFI)", "GRUB"]))
        bl_row.set_selected(bl_opts.index(self.config.bootloader))
        bl_row.connect("notify::selected", lambda r, _p: setattr(self.config, "bootloader", bl_opts[r.get_selected()]))
        group.add(bl_row)

        luks_pass_row = Adw.PasswordEntryRow(title=tr("lbl_luks_pass", self.lang))
        luks_pass_row.set_visible(self.config.encrypt_luks)
        luks_pass_row.connect("changed", lambda r: setattr(self.config, "luks_password", r.get_text()))

        luks_row = Adw.SwitchRow(title=tr("lbl_luks", self.lang))
        luks_row.set_active(self.config.encrypt_luks)
        luks_row.connect(
            "notify::active",
            lambda r, _p: (setattr(self.config, "encrypt_luks", r.get_active()), luks_pass_row.set_visible(r.get_active())),
        )
        group.add(luks_row)
        group.add(luks_pass_row)

        page.add(group)
        return page

    def _page_user(self) -> Gtk.Widget:
        page = Adw.PreferencesPage()
        group = Adw.PreferencesGroup(title=tr("user_title", self.lang), description=tr("user_desc", self.lang))

        fn_row = Adw.EntryRow(title=tr("lbl_fullname", self.lang))
        fn_row.set_text(self.config.full_name)
        fn_row.connect("changed", lambda r: setattr(self.config, "full_name", r.get_text()))
        group.add(fn_row)

        un_row = Adw.EntryRow(title=tr("lbl_username", self.lang))
        un_row.set_text(self.config.username)
        un_row.connect("changed", lambda r: setattr(self.config, "username", r.get_text().strip()))
        group.add(un_row)

        hn_row = Adw.EntryRow(title=tr("lbl_hostname", self.lang))
        hn_row.set_text(self.config.hostname)
        hn_row.connect("changed", lambda r: setattr(self.config, "hostname", r.get_text().strip()))
        group.add(hn_row)

        pw_row = Adw.PasswordEntryRow(title=tr("lbl_password", self.lang))
        pw_row.set_text(self.config.password)
        pw_row.connect("changed", lambda r: setattr(self.config, "password", r.get_text()))
        group.add(pw_row)

        pw2_row = Adw.PasswordEntryRow(title=tr("lbl_password_confirm", self.lang))
        pw2_row.set_text(self.config.password_confirm)
        pw2_row.connect("changed", lambda r: setattr(self.config, "password_confirm", r.get_text()))
        group.add(pw2_row)

        al_row = Adw.SwitchRow(title=tr("lbl_autologin", self.lang))
        al_row.set_active(self.config.autologin)
        al_row.connect("notify::active", lambda r, _p: setattr(self.config, "autologin", r.get_active()))
        group.add(al_row)

        page.add(group)
        return page

    def _page_packs(self) -> Gtk.Widget:
        page = Adw.PreferencesPage()
        group = Adw.PreferencesGroup(title=tr("packs_title", self.lang), description=tr("packs_desc", self.lang))

        switches = [
            ("pack_gaming", "pack_gaming_title", "pack_gaming_sub"),
            ("pack_daily", "pack_daily_title", "pack_daily_sub"),
            ("pack_workshop_dev", "pack_dev_title", "pack_dev_sub"),
            ("pack_workshop_creative", "pack_creative_title", "pack_creative_sub"),
            ("pack_workshop_vm", "pack_vm_title", "pack_vm_sub"),
            ("pack_beaver_extras", "pack_extras_title", "pack_extras_sub"),
        ]
        for attr, t_key, s_key in switches:
            row = Adw.SwitchRow(title=tr(t_key, self.lang), subtitle=tr(s_key, self.lang))
            row.set_active(bool(getattr(self.config, attr)))
            row.connect("notify::active", lambda r, _p, a=attr: setattr(self.config, a, r.get_active()))
            group.add(row)

        gpu_opts = ["auto", "amd", "intel", "nvidia", "virtual"]
        gpu_row = Adw.ComboRow(title=tr("lbl_gpu", self.lang))
        gpu_row.set_model(Gtk.StringList.new(["Auto (AMD + Intel Mesa)", "AMD (Radeon)", "Intel", "NVIDIA (DKMS)", "VM / Virtual"]))
        gpu_row.set_selected(gpu_opts.index(self.config.gpu_vendor))
        gpu_row.connect("notify::selected", lambda r, _p: setattr(self.config, "gpu_vendor", gpu_opts[r.get_selected()]))
        group.add(gpu_row)

        page.add(group)
        return page

    def _page_review(self) -> Gtk.Widget:
        page = Adw.PreferencesPage()
        group = Adw.PreferencesGroup(title=tr("review_title", self.lang), description=tr("review_desc", self.lang))

        dry_row = Adw.SwitchRow(title=tr("lbl_dry_run", self.lang), subtitle=tr("lbl_dry_run_sub", self.lang))
        dry_row.set_active(self.config.dry_run)
        dry_row.connect("notify::active", lambda r, _p: setattr(self.config, "dry_run", r.get_active()))
        group.add(dry_row)

        self.summary_label = Gtk.Label(xalign=0, wrap=True, selectable=True)
        self.summary_label.add_css_class("dambuilder-card")
        group.add(self.summary_label)
        page.add(group)
        self._refresh_summary()
        return page

    def _refresh_summary(self) -> None:
        if not hasattr(self, "summary_label"):
            return
        plan = build_install_plan(self.config)
        text = (
            f"🦫 {self.config.full_name} ({self.config.username}@{self.config.hostname})\n"
            f"💿 {self.config.disk_path} • {self.config.filesystem.upper()} • LUKS={self.config.encrypt_luks}\n"
            f"🐧 Kernel: {self.config.kernel} • Boot: {self.config.bootloader}\n"
            f"🌍 {self.config.timezone} • {self.config.locale} • {', '.join(self.config.keymaps)}\n"
            f"🎮 Gaming={self.config.pack_gaming} • Daily={self.config.pack_daily} • Dev={self.config.pack_workshop_dev}\n"
            f"🎨 Creative={self.config.pack_workshop_creative} • VM={self.config.pack_workshop_vm} • GPU={self.config.gpu_vendor}\n"
            f"📋 Steps: {len(plan)} • Dry-Run: {self.config.dry_run}"
        )
        self.summary_label.set_text(text)

    def _page_installing(self) -> Gtk.Widget:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14, valign=Gtk.Align.CENTER)
        title = Gtk.Label(label=tr("installing_title", self.lang))
        title.add_css_class("dambuilder-title")
        box.append(title)

        self.progress_bar = Gtk.ProgressBar()
        self.progress_bar.add_css_class("dambuilder-progress")
        self.progress_bar.set_show_text(True)
        box.append(self.progress_bar)

        self.progress_step_lbl = Gtk.Label(label="...")
        self.progress_step_lbl.add_css_class("dambuilder-subtitle")
        box.append(self.progress_step_lbl)

        expander = Gtk.Expander(label=tr("installing_logs", self.lang), expanded=True)
        self.log_buffer = Gtk.TextBuffer()
        tv = Gtk.TextView(buffer=self.log_buffer, editable=False, monospace=True)
        tv.add_css_class("dambuilder-log")
        scroller = Gtk.ScrolledWindow(min_content_height=240)
        scroller.set_child(tv)
        expander.set_child(scroller)
        box.append(expander)
        return self._wrap_page(box)

    def _page_done(self) -> Gtk.Widget:
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16, valign=Gtk.Align.CENTER, halign=Gtk.Align.CENTER)
        icon = Gtk.Label(label="🦫")
        icon.set_markup("<span size='xx-large'>🦫✅</span>")
        box.append(icon)

        title = Gtk.Label(label=tr("done_title", self.lang))
        title.add_css_class("dambuilder-title")
        box.append(title)

        self.done_desc_lbl = Gtk.Label(
            label=tr("done_desc_dry" if self.config.dry_run else "done_desc_real", self.lang),
            justify=Gtk.Justification.CENTER,
            wrap=True,
        )
        self.done_desc_lbl.add_css_class("dambuilder-subtitle")
        box.append(self.done_desc_lbl)

        btn_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        if not self.config.dry_run:
            rb = Gtk.Button(label=tr("btn_reboot", self.lang))
            rb.add_css_class("dambuilder-primary")
            rb.connect("clicked", lambda _b: subprocess.Popen(["systemctl", "reboot"]))
            btn_row.append(rb)
        close_btn = Gtk.Button(label=tr("btn_close", self.lang))
        close_btn.connect("clicked", lambda _b: self.close())
        btn_row.append(close_btn)
        box.append(btn_row)
        return self._wrap_page(box)

    def _on_toggle_language(self, _btn: Gtk.Button) -> None:
        self.lang = "en" if self.lang == "uk" else "uk"
        self.config.language = self.lang
        self.lang_btn.set_label("EN" if self.lang == "uk" else "UA")
        self._build_all_pages()
        self._update_nav_state()

    def _update_nav_state(self) -> None:
        name = PAGES[self.page_index]
        for idx, dot in enumerate(self.dots):
            dot.remove_css_class("active")
            dot.remove_css_class("done")
            if idx < self.page_index:
                dot.add_css_class("done")
            elif idx == self.page_index:
                dot.add_css_class("active")

        self.dots_box.set_visible(self.page_index < len(self.dots))
        self.back_btn.set_visible(name in ("locale", "disk", "user", "packs", "review"))
        self.next_btn.set_visible(name not in ("installing", "done"))
        self.back_btn.set_label(tr("btn_back", self.lang))
        self.next_btn.set_label(tr("btn_install", self.lang) if name == "review" else tr("btn_next", self.lang))
        if name == "review":
            self._refresh_summary()

    def _show_error(self, message: str) -> None:
        self.banner.set_title(message)
        self.banner.set_revealed(True)

    def _on_back(self, _btn: Gtk.Button) -> None:
        self.banner.set_revealed(False)
        if self.page_index > 0:
            self.page_index -= 1
            self.stack.set_visible_child_name(PAGES[self.page_index])
            self._update_nav_state()

    def _on_next(self, _btn: Gtk.Button) -> None:
        self.banner.set_revealed(False)
        name = PAGES[self.page_index]
        if name == "disk":
            errs = self.config.validate_disk(self.disks)
            if errs:
                self._show_error(tr(f"err_{errs[0]}", self.lang))
                return
        elif name == "user":
            errs = self.config.validate_user()
            if errs:
                self._show_error(tr(f"err_{errs[0]}", self.lang))
                return
        elif name == "review":
            errs = self.config.validate_all(self.disks)
            if errs:
                self._show_error(tr(f"err_{errs[0]}", self.lang))
                return
            self.page_index = PAGES.index("installing")
            self.stack.set_visible_child_name("installing")
            self._update_nav_state()
            self._start_install_thread()
            return

        if self.page_index < len(PAGES) - 1:
            self.page_index += 1
            self.stack.set_visible_child_name(PAGES[self.page_index])
            self._update_nav_state()

    def _append_log(self, text: str) -> None:
        end_iter = self.log_buffer.get_end_iter()
        self.log_buffer.insert(end_iter, text + "\n")

    def _start_install_thread(self) -> None:
        self.log_buffer.set_text("")
        if self.config.dry_run:
            self._append_log("🦫 Bobrinux DamBuilder — Safe Dry-Run Simulation")
            self._append_log(format_plan_text(build_install_plan(self.config), self.lang))
            self._append_log("\n--- Streaming execution ---")

        def _worker() -> None:
            ok, err = execute_plan(
                self.config,
                on_log=lambda m: GLib.idle_add(self._append_log, m),
                on_progress=lambda p, t: GLib.idle_add(
                    lambda: (self.progress_bar.set_fraction(p), self.progress_step_lbl.set_text(t))
                ),
            )
            self._install_ok = ok
            GLib.idle_add(self._on_install_finished, ok, err)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_install_finished(self, ok: bool, err: str) -> None:
        if not ok:
            self._show_error(err)
            return
        self.page_index = PAGES.index("done")
        self.done_desc_lbl.set_text(tr("done_desc_dry" if self.config.dry_run else "done_desc_real", self.lang))
        self.stack.set_visible_child_name("done")
        self._update_nav_state()


class DamBuilderApp(Adw.Application):
    def __init__(self, config: InstallConfig) -> None:
        super().__init__(application_id=APP_ID)
        self.config = config
        self.win: DamBuilderWindow | None = None

    def do_activate(self) -> None:  # type: ignore[override]
        if not self.win:
            self.win = DamBuilderWindow(self, self.config)
        self.win.present()
