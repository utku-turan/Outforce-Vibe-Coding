"""
Outforce Timer v1.1
Professional Windows desktop timer with Count Up/Count Down modes,
session logging, and a daily dashboard.
"""

import customtkinter as ctk
import ctypes
import sys
import webbrowser
from datetime import datetime
from pathlib import Path
from tkinter import messagebox

# Theme
ACCENT_COLOR = "#FF3131"
ACCENT_HOVER = ACCENT_COLOR
BG_COLOR = "#0d0d0d"
APP_ID = "Outforce.OutforceTimer.DesktopApp"
DEFAULT_COUNTDOWN_SECONDS = 15 * 60
APP_VERSION = "1.1"
WEBSITE_URL = "https://outforce.tech"
APP_INFO_TEXT = (
    f"Outforce Timer v{APP_VERSION}\n"
    "Vibe-coded by Outforce Technologies with Cursor\n"
    "Visit outforce.tech"
)


def get_app_dir() -> Path:
    """Return app-local directory for portable relative file operations."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def get_resource_path(filename: str) -> Path:
    """Resolve app-local resource path for dev mode and PyInstaller onefile."""
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        bundled_path = Path(meipass) / filename
        if bundled_path.exists():
            return bundled_path

    app_local_path = get_app_dir() / filename
    if app_local_path.exists():
        return app_local_path

    source_local_path = Path(__file__).resolve().parent / filename
    if source_local_path.exists():
        return source_local_path

    # Return the app-local path as final fallback.
    return app_local_path


LOG_FILE = get_app_dir() / "outforce_logs.txt"


def format_time(seconds: int) -> str:
    """Convert seconds to HH:MM:SS format."""
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


def clamp_seconds(seconds: int) -> int:
    """Clamp timer seconds to supported HH:MM:SS bounds."""
    return max(0, min(359999, seconds))


def parse_duration_to_seconds(duration_text: str) -> int:
    """Parse HH:MM:SS to seconds with safe fallback."""
    try:
        hh, mm, ss = duration_text.strip().split(":")
        return int(hh) * 3600 + int(mm) * 60 + int(ss)
    except (ValueError, AttributeError):
        return 0


class OutforceTimer(ctk.CTk):
    def __init__(self):
        # Window setup
        super().__init__()
        self.title(f"Outforce Timer v{APP_VERSION}")
        self.geometry("480x620")
        self.resizable(False, False)

        # Theme setup
        ctk.set_appearance_mode("dark")
        self.configure(fg_color=BG_COLOR)

        # Timer state
        self.current_seconds = 0
        self.initial_seconds = 0
        self.running = False
        self.paused = False
        self.after_id: str | None = None
        self.dashboard_after_id: str | None = None
        self.start_timestamp: str | None = None

        # Build and initialize UI
        self._build_ui()
        self._update_display()
        self._apply_windows_branding()
        self.update_dashboard()
        self._schedule_dashboard_refresh()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self):
        # Main container
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=24, pady=24)

        # Top: Mode toggle + info button
        top_row = ctk.CTkFrame(main, fg_color="transparent")
        top_row.pack(fill="x", pady=(0, 20))
        self.mode_var = ctk.StringVar(value="Count Up")
        self.mode_switch = ctk.CTkSegmentedButton(
            top_row,
            values=["Count Up", "Count Down"],
            variable=self.mode_var,
            command=self._on_mode_change,
            selected_color=ACCENT_COLOR,
            selected_hover_color=ACCENT_HOVER,
            unselected_color=("gray30", "gray25"),
            unselected_hover_color=("gray35", "gray30"),
        )
        self.mode_switch.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.info_btn = ctk.CTkButton(
            top_row,
            text="i",
            width=28,
            height=28,
            corner_radius=14,
            fg_color=("gray28", "gray22"),
            hover_color=("gray38", "gray30"),
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._show_info,
        )
        self.info_btn.pack(side="right")

        # Middle: Large digital display (output only)
        display_frame = ctk.CTkFrame(main, fg_color="transparent")
        display_frame.pack(fill="x", pady=(20, 12))
        self.display_entry = ctk.CTkEntry(
            display_frame,
            font=ctk.CTkFont(family="Consolas", size=64, weight="bold"),
            justify="center",
            fg_color=("gray18", "gray14"),
            border_color=("gray35", "gray30"),
            border_width=2,
            height=80,
            width=340,
        )
        self.display_entry.pack(anchor="center")
        self.display_entry.insert(0, "00:00:00")
        self._set_display_readonly(True)

        # Countdown controls (only visible in Count Down mode)
        self.countdown_frame = ctk.CTkFrame(main, fg_color="transparent")
        self.countdown_frame.pack(fill="x", pady=(0, 8))

        quick_frame = ctk.CTkFrame(self.countdown_frame, fg_color="transparent")
        quick_frame.pack(fill="x", pady=(0, 8))
        quick_row = ctk.CTkFrame(quick_frame, fg_color="transparent")
        quick_row.pack(anchor="w")
        ctk.CTkLabel(
            quick_row,
            text="Quick Duration",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).pack(side="left", padx=(0, 8))
        quick_buttons_row = ctk.CTkFrame(quick_row, fg_color="transparent")
        quick_buttons_row.pack(side="left")
        self.quick_buttons = []
        for minutes in [15, 30, 45, 60]:
            btn = ctk.CTkButton(
                quick_buttons_row,
                text=f"{minutes}m",
                width=52,
                height=22,
                fg_color=("gray30", "gray24"),
                hover_color=("gray40", "gray30"),
                font=ctk.CTkFont(size=10, weight="bold"),
                command=lambda m=minutes: self._on_quick_duration(m),
            )
            btn.pack(side="left", padx=(0, 4))
            self.quick_buttons.append(btn)

        adjust_frame = ctk.CTkFrame(self.countdown_frame, fg_color="transparent")
        adjust_frame.pack(fill="x", pady=(0, 10))
        adjust_row = ctk.CTkFrame(adjust_frame, fg_color="transparent")
        adjust_row.pack(anchor="w")
        ctk.CTkLabel(
            adjust_row,
            text="Fine Adjust",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).pack(side="left", padx=(0, 8))
        adjust_buttons_row = ctk.CTkFrame(adjust_row, fg_color="transparent")
        adjust_buttons_row.pack(side="left")
        self.adjust_buttons = []
        for label, delta in [("-5m", -5), ("-1m", -1), ("+1m", 1), ("+5m", 5)]:
            btn = ctk.CTkButton(
                adjust_buttons_row,
                text=label,
                width=52,
                height=22,
                fg_color=("gray30", "gray24"),
                hover_color=("gray40", "gray30"),
                font=ctk.CTkFont(size=10, weight="bold"),
                command=lambda d=delta: self._on_adjust_minutes(d),
            )
            btn.pack(side="left", padx=(0, 4))
            self.adjust_buttons.append(btn)

        self._update_input_visibility()

        # Buttons (precise controls, center-aligned, side-by-side underneath timer)
        self.btn_outer = ctk.CTkFrame(main, fg_color="transparent")
        self.btn_outer.pack(pady=(8, 10), fill="x")
        btn_frame = ctk.CTkFrame(self.btn_outer, fg_color="transparent")
        btn_frame.pack(anchor="center")

        self.smart_btn = ctk.CTkButton(
            btn_frame,
            text="Start",
            command=self._on_smart_action,
            fg_color=ACCENT_COLOR,
            hover_color=ACCENT_HOVER,
            font=ctk.CTkFont(size=13, weight="bold"),
            height=34,
            width=112,
        )
        self.smart_btn.pack(side="left", padx=(0, 8))

        self.end_btn = ctk.CTkButton(
            btn_frame,
            text="Stop & Log",
            command=self._on_end,
            fg_color=("gray50", "gray40"),
            hover_color=("gray60", "gray50"),
            font=ctk.CTkFont(size=13, weight="bold"),
            height=34,
            width=128,
        )
        self.end_btn.pack(side="left", padx=(0, 8))

        self.reset_btn = ctk.CTkButton(
            btn_frame,
            text="Reset",
            command=self._on_reset,
            fg_color=("gray45", "gray35"),
            hover_color=("gray55", "gray45"),
            font=ctk.CTkFont(size=13, weight="bold"),
            height=34,
            width=112,
        )
        self.reset_btn.pack(side="left")
        # Default quick duration preset for countdown mode.
        self.initial_seconds = DEFAULT_COUNTDOWN_SECONDS

        # Daily dashboard
        dashboard_header = ctk.CTkFrame(main, fg_color="transparent")
        dashboard_header.pack(fill="x", pady=(6, 4))
        ctk.CTkLabel(
            dashboard_header,
            text="Today's Sessions",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=ACCENT_COLOR,
        ).pack(side="left")
        self.total_time_label = ctk.CTkLabel(
            dashboard_header,
            text="Total Time: 00:00:00",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=ACCENT_COLOR,
        )
        self.total_time_label.pack(side="right")
        self.dashboard_box = ctk.CTkTextbox(
            main,
            height=110,
            fg_color="#080808",
            border_color=("gray30", "gray22"),
            border_width=1,
            font=ctk.CTkFont(size=12),
            wrap="word",
        )
        self.dashboard_box.pack(fill="x")
        try:
            self.dashboard_box._textbox.tag_configure("row_even", background="#101010")
            self.dashboard_box._textbox.tag_configure("row_odd", background="#161616")
        except Exception:
            pass
        self.dashboard_box.configure(state="disabled")

        # Settings frame
        self.settings_frame = ctk.CTkFrame(main, fg_color=("gray20", "gray15"), corner_radius=8)
        self.settings_frame.pack(fill="x", pady=(14, 0), padx=0)

        ctk.CTkLabel(
            self.settings_frame,
            text="Settings",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(anchor="w", padx=16, pady=(14, 6))

        self.topmost_var = ctk.BooleanVar(value=False)
        self.topmost_cb = ctk.CTkCheckBox(
            self.settings_frame,
            text="Stay on Top",
            variable=self.topmost_var,
            command=self._on_topmost_change,
            fg_color=ACCENT_COLOR,
            hover_color=ACCENT_HOVER,
            border_color=ACCENT_COLOR,
            checkmark_color=("white", "white"),
        )
        self.topmost_cb.pack(anchor="w", padx=16, pady=(0, 14))
        self._on_topmost_change()

        footer_row = ctk.CTkFrame(main, fg_color="transparent")
        footer_row.pack(side="bottom", pady=(10, 0))
        ctk.CTkLabel(
            footer_row,
            text="Vibe-coded by ",
            font=ctk.CTkFont(size=10),
            text_color=("gray55", "gray50"),
        ).pack(side="left")
        footer_link = ctk.CTkLabel(
            footer_row,
            text="Outforce",
            font=ctk.CTkFont(size=10, underline=True),
            text_color=ACCENT_COLOR,
            cursor="hand2",
        )
        footer_link.pack(side="left")
        footer_link.bind("<Button-1>", lambda _event: self._open_website())
        ctk.CTkLabel(
            footer_row,
            text=" using Cursor | 02.2026",
            font=ctk.CTkFont(size=10),
            text_color=("gray55", "gray50"),
        ).pack(side="left")

    def _update_input_visibility(self):
        if self.mode_var.get() == "Count Down":
            if hasattr(self, "btn_outer"):
                self.countdown_frame.pack(fill="x", pady=(0, 16), before=self.btn_outer)
            else:
                self.countdown_frame.pack(fill="x", pady=(0, 16))
        else:
            self.countdown_frame.pack_forget()

    def _cancel_timer(self):
        """Safely cancel any scheduled tick callback."""
        if self.after_id is not None:
            try:
                self.after_cancel(self.after_id)
            except Exception:
                pass
            self.after_id = None

    def _schedule_dashboard_refresh(self):
        """Refresh dashboard periodically so day rollovers update automatically."""
        if self.dashboard_after_id is not None:
            try:
                self.after_cancel(self.dashboard_after_id)
            except Exception:
                pass
            self.dashboard_after_id = None
        self.dashboard_after_id = self.after(60000, self._dashboard_refresh_tick)

    def _dashboard_refresh_tick(self):
        self.dashboard_after_id = None
        self.update_dashboard()
        self._schedule_dashboard_refresh()

    def _clear_session_tracking(self):
        """Clear session markers so the next Start begins a fresh session."""
        self.start_timestamp = None

    def _set_display_readonly(self, readonly: bool):
        """Lock/unlock display entry."""
        if readonly:
            self.display_entry.configure(state="disabled", insertwidth=0)
        else:
            self.display_entry.configure(state="normal", insertwidth=2)

    def _set_countdown_inputs_enabled(self, enabled: bool):
        """Enable/disable all countdown editing controls."""
        state = "normal" if enabled else "disabled"
        for btn in self.quick_buttons + self.adjust_buttons:
            btn.configure(state=state)

    def _apply_countdown_seconds(self, seconds: int):
        """Apply countdown value to state and main display."""
        seconds = clamp_seconds(seconds)
        self.initial_seconds = seconds
        self.current_seconds = seconds
        self._update_display()

    def _on_quick_duration(self, minutes: int):
        if self.mode_var.get() != "Count Down" or self.running or self.paused:
            return
        self._apply_countdown_seconds(minutes * 60)

    def _on_adjust_minutes(self, delta_minutes: int):
        if self.mode_var.get() != "Count Down" or self.running or self.paused:
            return
        current = self.current_seconds
        self._apply_countdown_seconds(current + delta_minutes * 60)

    def _on_mode_change(self, value: str):
        # If mode changes mid-session, hard reset state to avoid value leakage.
        if self.running or self.paused:
            self.running = False
            self.paused = False
            self._cancel_timer()
            self._clear_session_tracking()

        self._update_input_visibility()
        if value == "Count Up":
            self.current_seconds = 0
            self.initial_seconds = 0
            self._update_display()
            self._set_countdown_inputs_enabled(False)
        else:
            if self.initial_seconds <= 0:
                self.initial_seconds = DEFAULT_COUNTDOWN_SECONDS
            self._apply_countdown_seconds(self.initial_seconds)
            self._set_countdown_inputs_enabled(True)
        self._update_smart_button_label()

    def _update_display(self):
        text = format_time(self.current_seconds)
        self.display_entry.configure(state="normal")
        self.display_entry.delete(0, "end")
        self.display_entry.insert(0, text)
        self._set_display_readonly(True)

    def _update_smart_button_label(self):
        if not self.running and not self.paused:
            self.smart_btn.configure(text="Start")
        elif self.running:
            self.smart_btn.configure(text="Pause")
        else:
            self.smart_btn.configure(text="Continue")

    def _on_smart_action(self):
        if not self.running and not self.paused:
            # Start
            if self.mode_var.get() == "Count Down":
                if self.initial_seconds <= 0:
                    messagebox.showwarning(
                        "Invalid Countdown Value",
                        "Set a countdown value greater than 00:00:00 before starting.",
                    )
                    return
                self._set_countdown_inputs_enabled(False)
            self.start_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.running = True
            self._cancel_timer()
            self._tick()
        elif self.running:
            # Pause
            self.running = False
            self.paused = True
            self._cancel_timer()
        else:
            # Continue
            self.paused = False
            self.running = True
            self._cancel_timer()
            self._tick()
        self._update_smart_button_label()

    def _tick(self):
        # Current callback is now running; clear handle and re-schedule only once.
        self.after_id = None
        if not self.running:
            return

        if self.mode_var.get() == "Count Up":
            self.current_seconds += 1
        else:
            self.current_seconds -= 1
            if self.current_seconds <= 0:
                self.current_seconds = 0
                self.running = False
                self.paused = False
                self._update_smart_button_label()
                self._update_display()
                self._set_countdown_inputs_enabled(True)
                self._log_session()
                self._clear_session_tracking()
                return

        self._update_display()
        # Keep only one active loop even if user clicks rapidly.
        self.after_id = self.after(1000, self._tick)

    def _on_end(self):
        if self.running or self.paused:
            self._log_session()
            self.running = False
            self.paused = False
            self._cancel_timer()
        self._clear_session_tracking()
        if self.mode_var.get() == "Count Up":
            self.current_seconds = 0
        else:
            if self.initial_seconds <= 0:
                self.initial_seconds = DEFAULT_COUNTDOWN_SECONDS
            self.current_seconds = self.initial_seconds
            self._set_countdown_inputs_enabled(True)
        self._update_display()
        self._update_smart_button_label()

    def _on_reset(self):
        """Reset without logging and clear session timestamps."""
        self.running = False
        self.paused = False
        self._cancel_timer()
        self._clear_session_tracking()

        if self.mode_var.get() == "Count Up":
            self.current_seconds = 0
        else:
            # Reset countdown to the last selected value; if none, fallback to default preset.
            if self.initial_seconds > 0:
                self.current_seconds = self.initial_seconds
            else:
                self.initial_seconds = DEFAULT_COUNTDOWN_SECONDS
                self.current_seconds = self.initial_seconds
            self._set_countdown_inputs_enabled(True)

        self._update_display()
        self._update_smart_button_label()

    def _get_duration_for_log(self, mode: str) -> str:
        """Return elapsed duration for the current session in HH:MM:SS."""
        if mode == "Count Down":
            elapsed = max(0, self.initial_seconds - self.current_seconds)
            return format_time(elapsed)
        return format_time(max(0, self.current_seconds))

    def _log_session(self):
        end_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        start_timestamp = self.start_timestamp or end_timestamp
        mode = self.mode_var.get()
        duration = self._get_duration_for_log(mode)
        line = f"{start_timestamp}; {end_timestamp}; {mode}; {duration}\n"
        try:
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(line)
            self.update_dashboard()
        except OSError as exc:
            messagebox.showerror(
                "Log Write Error",
                f"Could not write to log file:\n{LOG_FILE}\n\n{exc}",
            )

    def update_dashboard(self):
        """Load today's sessions into dashboard (newest first)."""
        today = datetime.now().strftime("%Y-%m-%d")
        entries_for_today = []
        total_today_seconds = 0
        try:
            if LOG_FILE.exists():
                with open(LOG_FILE, "r", encoding="utf-8") as f:
                    for line in f:
                        clean = line.strip()
                        if clean.startswith(today):
                            parts = [part.strip() for part in clean.split(";")]
                            if len(parts) >= 4:
                                start_time = parts[0].split(" ")[-1]
                                end_time = parts[1].split(" ")[-1]
                                duration = parts[3]
                                total_today_seconds += parse_duration_to_seconds(duration)
                                entries_for_today.append(
                                    f"{start_time} -> {end_time} | {duration}"
                                )
        except OSError:
            entries_for_today = []
            total_today_seconds = 0

        self.total_time_label.configure(text=f"Total Time: {format_time(total_today_seconds)}")

        rows = list(reversed(entries_for_today))
        self.dashboard_box.configure(state="normal")
        self.dashboard_box.delete("1.0", "end")
        if rows:
            for idx, row in enumerate(rows):
                tag = "row_even" if idx % 2 == 0 else "row_odd"
                try:
                    self.dashboard_box.insert("end", row + "\n", tag)
                except TypeError:
                    self.dashboard_box.insert("end", row + "\n")
        else:
            self.dashboard_box.insert("1.0", "No sessions recorded yet today.")
        self.dashboard_box.configure(state="disabled")

    def _on_topmost_change(self):
        self.attributes("-topmost", self.topmost_var.get())

    def _show_info(self):
        if hasattr(self, "info_window") and self.info_window.winfo_exists():
            self.info_window.lift()
            self.info_window.focus_force()
            return

        self.info_window = ctk.CTkToplevel(self)
        self.info_window.title("About Outforce Timer")
        self.info_window.geometry("420x170")
        self.info_window.resizable(False, False)
        self.info_window.transient(self)
        self.info_window.grab_set()
        try:
            self.info_window.iconbitmap(str(get_resource_path("logo.ico")))
        except Exception:
            pass

        frame = ctk.CTkFrame(self.info_window, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            frame,
            text=f"Outforce Timer v{APP_VERSION}",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=("gray95", "gray95"),
        ).pack(anchor="w")

        ctk.CTkLabel(
            frame,
            text="Vibe-coded by Outforce Technologies with Cursor",
            font=ctk.CTkFont(size=12),
            text_color=("gray85", "gray85"),
        ).pack(anchor="w", pady=(8, 8))

        link_label = ctk.CTkLabel(
            frame,
            text="Visit outforce.tech",
            font=ctk.CTkFont(size=12, underline=True),
            text_color=ACCENT_COLOR,
            cursor="hand2",
        )
        link_label.pack(anchor="w")
        link_label.bind("<Button-1>", lambda _event: self._open_website())

        ctk.CTkButton(
            frame,
            text="Close",
            width=80,
            height=30,
            fg_color=("gray40", "gray34"),
            hover_color=("gray50", "gray42"),
            command=self.info_window.destroy,
        ).pack(anchor="e", pady=(14, 0))

    def _open_website(self):
        """Open official Outforce website safely."""
        try:
            webbrowser.open(WEBSITE_URL)
        except Exception as exc:
            messagebox.showerror(
                "Open Link Error",
                f"Could not open website:\n{WEBSITE_URL}\n\n{exc}",
            )

    def _apply_windows_branding(self):
        """Apply Windows-specific icon/taskbar/title-bar branding with safe fallbacks."""
        if sys.platform != "win32":
            return

        # Ensure taskbar uses the app's explicit model id.
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
        except Exception:
            pass

        # Try to set the window icon from logo.ico without crashing if missing.
        icon_path = get_resource_path("logo.ico")
        try:
            self.iconbitmap(str(icon_path))
        except Exception:
            pass

        # Apply dark title bar when supported on Windows 10+.
        self.after(0, self._apply_dark_title_bar)

    def _apply_dark_title_bar(self):
        """Enable dark title bar on Windows when supported by DWM."""
        if sys.platform != "win32":
            return
        try:
            hwnd = ctypes.c_void_p(self.winfo_id())
            value = ctypes.c_int(1)
            for attr in (20, 19):
                result = ctypes.windll.dwmapi.DwmSetWindowAttribute(
                    hwnd,
                    attr,
                    ctypes.byref(value),
                    ctypes.sizeof(value),
                )
                if result == 0:
                    break
        except Exception:
            # Unsupported Windows build or API failure; keep default title bar.
            pass

    def _on_close(self):
        """Release scheduled callbacks before destroying window."""
        self.running = False
        self.paused = False
        self._cancel_timer()
        if self.dashboard_after_id is not None:
            try:
                self.after_cancel(self.dashboard_after_id)
            except Exception:
                pass
            self.dashboard_after_id = None
        self.destroy()

    def run(self):
        self.mainloop()


if __name__ == "__main__":
    app = OutforceTimer()
    app.run()
