"""
Custom Key & Text Scheduler – GUI Edition
-----------------------------------------
Features:
  • Countdown or exact-time scheduling
  • Analog clock picker (tkTimePicker) or spinbox fallback
  • Optional text to type (before or after the key sequence)
  • Macro recorder (physical keys) + manual key-name entry
  • Select a specific target window and optionally force-focus it
"""

import sys
import time
import threading
from datetime import datetime, timedelta
from typing import List, Optional, Tuple

import tkinter as tk
from tkinter import ttk, messagebox

# Third-party
import keyboard
import pyautogui

# Windows-specific (window enumeration & focus)
try:
    import win32gui
    import win32con
    import win32process
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False

# Optional analog clock
try:
    from tktimepicker import AnalogPicker, AnalogThemes, constants as tp_constants
    HAS_ANALOG = True
except ImportError:
    HAS_ANALOG = False


# ──────────────────────────────────────────────
# Utility helpers
# ──────────────────────────────────────────────

def list_visible_windows() -> List[Tuple[int, str]]:
    """Return list of (hwnd, title) for visible top-level windows that have a title."""
    windows = []
    if not HAS_WIN32:
        return windows

    def enum_handler(hwnd, _):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd)
            if title and title.strip():
                windows.append((hwnd, title))
        return True

    win32gui.EnumWindows(enum_handler, None)
    # Sort by title for convenience
    windows.sort(key=lambda x: x[1].lower())
    return windows


def force_focus(hwnd: int) -> bool:
    """Bring the given window to the foreground. Returns True on success."""
    if not HAS_WIN32 or not hwnd:
        return False
    try:
        # Restore if minimized
        if win32gui.IsIconic(hwnd):
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        win32gui.SetForegroundWindow(hwnd)
        time.sleep(0.15)  # allow focus to settle
        return True
    except Exception:
        return False


def parse_duration(text: str) -> Optional[timedelta]:
    """Parse strings such as '5 mins', '30 secs', '1.5 hours'."""
    import re
    text = text.lower().strip()
    if not text:
        return None

    hours = minutes = seconds = 0.0
    h = re.search(r'(\d+(?:\.\d+)?)\s*(?:h|hr|hour|hours)', text)
    m = re.search(r'(\d+(?:\.\d+)?)\s*(?:m|min|mins|minute|minutes)', text)
    s = re.search(r'(\d+(?:\.\d+)?)\s*(?:s|sec|secs|second|seconds)', text)

    if h:
        hours = float(h.group(1))
    if m:
        minutes = float(m.group(1))
    if s:
        seconds = float(s.group(1))

    if not (h or m or s):
        # plain number → treat as minutes
        try:
            minutes = float(text)
        except ValueError:
            return None

    return timedelta(hours=hours, minutes=minutes, seconds=seconds)


# ──────────────────────────────────────────────
# Main Application
# ──────────────────────────────────────────────

class KeySchedulerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Custom Key & Text Scheduler")
        self.geometry("720x780")
        self.minsize(640, 700)
        self.resizable(True, True)

        # State
        self.recorded_keys: List[str] = []
        self.is_recording = False
        self.keyboard_hook = None
        self.target_hwnd: Optional[int] = None
        self.countdown_thread: Optional[threading.Thread] = None
        self.stop_event = threading.Event()

        self._build_ui()
        self._refresh_windows()

    # ──────────── UI Construction ────────────

    def _build_ui(self):
        main = ttk.Frame(self, padding=12)
        main.pack(fill="both", expand=True)

        # ── 1. Timer section ──
        timer_frame = ttk.LabelFrame(main, text="1. Timer", padding=10)
        timer_frame.pack(fill="x", pady=(0, 10))

        self.timer_mode = tk.StringVar(value="duration")
        ttk.Radiobutton(timer_frame, text="Countdown duration",
                        variable=self.timer_mode, value="duration",
                        command=self._on_timer_mode_change).grid(row=0, column=0, sticky="w")
        ttk.Radiobutton(timer_frame, text="Exact clock time",
                        variable=self.timer_mode, value="exact",
                        command=self._on_timer_mode_change).grid(row=0, column=1, sticky="w", padx=20)

        # Duration row
        self.duration_row = ttk.Frame(timer_frame)
        self.duration_row.grid(row=1, column=0, columnspan=3, sticky="ew", pady=6)
        ttk.Label(self.duration_row, text="Duration (e.g. 5 mins, 30 secs):").pack(side="left")
        self.duration_var = tk.StringVar(value="10 secs")
        ttk.Entry(self.duration_row, textvariable=self.duration_var, width=25).pack(side="left", padx=8)

        # Exact time row
        self.exact_row = ttk.Frame(timer_frame)
        # (will be shown/hidden)
        ttk.Label(self.exact_row, text="Time (HH:MM or HH:MM:SS):").pack(side="left")
        self.exact_time_var = tk.StringVar()
        ttk.Entry(self.exact_row, textvariable=self.exact_time_var, width=12).pack(side="left", padx=6)
        ttk.Button(self.exact_row, text="Open Clock…", command=self._open_clock_picker).pack(side="left", padx=4)

        self._on_timer_mode_change()  # initial visibility

        # ── 2. Text section ──
        text_frame = ttk.LabelFrame(main, text="2. Text to type (optional)", padding=10)
        text_frame.pack(fill="x", pady=(0, 10))

        self.text_var = tk.StringVar()
        ttk.Entry(text_frame, textvariable=self.text_var).pack(fill="x", pady=(0, 6))

        order_frame = ttk.Frame(text_frame)
        order_frame.pack(fill="x")
        self.text_order = tk.StringVar(value="before")
        ttk.Radiobutton(order_frame, text="Text BEFORE keys", variable=self.text_order, value="before").pack(side="left")
        ttk.Radiobutton(order_frame, text="Text AFTER keys", variable=self.text_order, value="after").pack(side="left", padx=15)
        ttk.Radiobutton(order_frame, text="No text", variable=self.text_order, value="none").pack(side="left")

        # ── 3. Keys / Macro section ──
        keys_frame = ttk.LabelFrame(main, text="3. Key sequence / Macro", padding=10)
        keys_frame.pack(fill="both", expand=True, pady=(0, 10))

        # Manual entry
        manual_row = ttk.Frame(keys_frame)
        manual_row.pack(fill="x", pady=(0, 6))
        ttk.Label(manual_row, text="Type key names (space-separated):").pack(side="left")
        self.manual_keys_var = tk.StringVar()
        ttk.Entry(manual_row, textvariable=self.manual_keys_var).pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(manual_row, text="Add", command=self._add_manual_keys).pack(side="left")

        # Recorder controls
        rec_row = ttk.Frame(keys_frame)
        rec_row.pack(fill="x", pady=4)
        self.record_btn = ttk.Button(rec_row, text="● Start Recording", command=self._toggle_recording)
        self.record_btn.pack(side="left")
        ttk.Button(rec_row, text="Clear All", command=self._clear_keys).pack(side="left", padx=8)
        self.rec_status = ttk.Label(rec_row, text="Idle", foreground="gray")
        self.rec_status.pack(side="left", padx=10)

        # Live list of keys
        list_frame = ttk.Frame(keys_frame)
        list_frame.pack(fill="both", expand=True, pady=6)
        self.keys_listbox = tk.Listbox(list_frame, height=6, selectmode="extended")
        self.keys_listbox.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.keys_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.keys_listbox.config(yscrollcommand=scrollbar.set)

        # ── 4. Target window section ──
        win_frame = ttk.LabelFrame(main, text="4. Target window (optional)", padding=10)
        win_frame.pack(fill="x", pady=(0, 10))

        win_row = ttk.Frame(win_frame)
        win_row.pack(fill="x")
        ttk.Label(win_row, text="Window:").pack(side="left")
        self.window_combo = ttk.Combobox(win_row, state="readonly", width=60)
        self.window_combo.pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(win_row, text="Refresh", command=self._refresh_windows).pack(side="left")

        self.force_focus_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(win_frame,
                        text="Force focus on selected window before sending (recommended)",
                        variable=self.force_focus_var).pack(anchor="w", pady=(6, 0))

        if not HAS_WIN32:
            ttk.Label(win_frame,
                      text="⚠ pywin32 not found – window targeting disabled",
                      foreground="orange").pack(anchor="w")

        # ── 5. Action & status ──
        action_frame = ttk.Frame(main)
        action_frame.pack(fill="x", pady=8)

        self.start_btn = ttk.Button(action_frame, text="▶  Start Scheduler", command=self._start)
        self.start_btn.pack(side="left", ipadx=10, ipady=4)

        self.stop_btn = ttk.Button(action_frame, text="■ Stop", command=self._stop, state="disabled")
        self.stop_btn.pack(side="left", padx=10)

        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(action_frame, textvariable=self.status_var, font=("", 10, "bold")).pack(side="left", padx=15)

        # Countdown display
        self.countdown_var = tk.StringVar(value="")
        ttk.Label(main, textvariable=self.countdown_var, font=("", 14)).pack(pady=4)

    # ──────────── Timer mode helpers ────────────

    def _on_timer_mode_change(self):
        if self.timer_mode.get() == "duration":
            self.exact_row.grid_remove()
            self.duration_row.grid()
        else:
            self.duration_row.grid_remove()
            self.exact_row.grid(row=1, column=0, columnspan=3, sticky="ew", pady=6)

    def _open_clock_picker(self):
        """Open analog clock (if available) or spinbox dialog."""
        if HAS_ANALOG:
            self._open_analog_picker()
        else:
            self._open_spinbox_picker()

    def _open_analog_picker(self):
        top = tk.Toplevel(self)
        top.title("Select Time")
        top.resizable(False, False)
        top.transient(self)
        top.grab_set()

        picker = AnalogPicker(top, type=tp_constants.HOURS24)
        picker.pack(expand=True, fill="both", padx=10, pady=10)
        theme = AnalogThemes(picker)
        theme.setNavyBlue()

        def accept():
            # AnalogPicker.time() returns (hour, minute, period) for 12h
            # For HOURS24 it still works; we read hours & minutes
            h = picker.hours()
            m = picker.minutes()
            self.exact_time_var.set(f"{h:02d}:{m:02d}:00")
            top.destroy()

        ttk.Button(top, text="OK", command=accept).pack(pady=8)
        top.wait_window()

    def _open_spinbox_picker(self):
        top = tk.Toplevel(self)
        top.title("Select Time")
        top.resizable(False, False)
        top.transient(self)
        top.grab_set()

        frame = ttk.Frame(top, padding=15)
        frame.pack()

        now = datetime.now()
        hour_var = tk.StringVar(value=f"{now.hour:02d}")
        min_var = tk.StringVar(value=f"{now.minute:02d}")
        sec_var = tk.StringVar(value="00")

        ttk.Label(frame, text="Hour").grid(row=0, column=0)
        ttk.Spinbox(frame, from_=0, to=23, width=5, textvariable=hour_var, format="%02.0f").grid(row=1, column=0, padx=4)
        ttk.Label(frame, text="Minute").grid(row=0, column=1)
        ttk.Spinbox(frame, from_=0, to=59, width=5, textvariable=min_var, format="%02.0f").grid(row=1, column=1, padx=4)
        ttk.Label(frame, text="Second").grid(row=0, column=2)
        ttk.Spinbox(frame, from_=0, to=59, width=5, textvariable=sec_var, format="%02.0f").grid(row=1, column=2, padx=4)

        def accept():
            self.exact_time_var.set(f"{int(hour_var.get()):02d}:{int(min_var.get()):02d}:{int(sec_var.get()):02d}")
            top.destroy()

        ttk.Button(frame, text="OK", command=accept).grid(row=2, column=0, columnspan=3, pady=12)
        top.wait_window()

    # ──────────── Key / Macro helpers ────────────

    def _add_manual_keys(self):
        raw = self.manual_keys_var.get().strip().lower()
        if not raw:
            return
        for k in raw.split():
            if k:
                self.recorded_keys.append(k)
                self.keys_listbox.insert("end", k)
        self.manual_keys_var.set("")

    def _toggle_recording(self):
        if self.is_recording:
            self._stop_recording()
        else:
            self._start_recording()

    def _start_recording(self):
        self.is_recording = True
        self.record_btn.config(text="■ Stop Recording")
        self.rec_status.config(text="● RECORDING – press keys now… (Esc to finish)", foreground="red")

        def on_key(event):
            if event.event_type == keyboard.KEY_DOWN:
                name = event.name
                if name == "esc":
                    # schedule stop on main thread
                    self.after(0, self._stop_recording)
                    return
                self.recorded_keys.append(name)
                self.after(0, lambda n=name: self.keys_listbox.insert("end", n))

        self.keyboard_hook = keyboard.hook(on_key)

    def _stop_recording(self):
        if self.keyboard_hook:
            keyboard.unhook(self.keyboard_hook)
            self.keyboard_hook = None
        self.is_recording = False
        self.record_btn.config(text="● Start Recording")
        self.rec_status.config(text=f"Recorded {len(self.recorded_keys)} key(s)", foreground="green")

    def _clear_keys(self):
        self.recorded_keys.clear()
        self.keys_listbox.delete(0, "end")
        self.rec_status.config(text="Cleared", foreground="gray")

    # ──────────── Window list ────────────

    def _refresh_windows(self):
        self.window_list = list_visible_windows()
        titles = [title for _, title in self.window_list]
        self.window_combo["values"] = titles
        if titles:
            self.window_combo.current(0)
        else:
            self.window_combo.set("")

    def _get_selected_hwnd(self) -> Optional[int]:
        idx = self.window_combo.current()
        if idx < 0 or idx >= len(self.window_list):
            return None
        return self.window_list[idx][0]

    # ──────────── Execution ────────────

    def _start(self):
        # Validate keys
        if not self.recorded_keys:
            messagebox.showwarning("No keys", "Please add at least one key (type or record).")
            return

        # Determine target time
        now = datetime.now()
        if self.timer_mode.get() == "duration":
            delta = parse_duration(self.duration_var.get())
            if delta is None:
                messagebox.showerror("Invalid duration", "Could not parse the duration string.")
                return
            target = now + delta
        else:
            raw = self.exact_time_var.get().strip()
            try:
                if raw.count(":") == 1:
                    t = datetime.strptime(raw, "%H:%M").time()
                else:
                    t = datetime.strptime(raw, "%H:%M:%S").time()
            except ValueError:
                messagebox.showerror("Invalid time", "Use HH:MM or HH:MM:SS format.")
                return
            target = datetime.combine(now.date(), t)
            if target <= now:
                target += timedelta(days=1)

        # Text handling
        text = self.text_var.get()
        order = self.text_order.get()
        if order == "none":
            text = ""

        # Target window
        hwnd = self._get_selected_hwnd() if self.force_focus_var.get() else None

        # UI lock
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.stop_event.clear()

        # Launch countdown in background thread
        self.countdown_thread = threading.Thread(
            target=self._run_countdown,
            args=(target, list(self.recorded_keys), text, order, hwnd),
            daemon=True
        )
        self.countdown_thread.start()

    def _stop(self):
        self.stop_event.set()
        self.status_var.set("Stopping…")
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")

    def _run_countdown(self, target: datetime, keys: List[str], text: str, order: str, hwnd: Optional[int]):
        try:
            while not self.stop_event.is_set():
                remaining = target - datetime.now()
                total = int(remaining.total_seconds())
                if total <= 0:
                    break
                h, rem = divmod(total, 3600)
                m, s = divmod(rem, 60)
                self.countdown_var.set(f"Time remaining: {h:02d}h {m:02d}m {s:02d}s")
                self.status_var.set("Counting down…")
                time.sleep(0.2)

            if self.stop_event.is_set():
                self.countdown_var.set("Cancelled")
                self.status_var.set("Cancelled by user")
                return

            self.countdown_var.set("Firing now…")
            self.status_var.set("Sending…")

            # Optional focus
            if hwnd:
                force_focus(hwnd)

            # Send according to order
            if order == "before" and text:
                pyautogui.write(text)
                time.sleep(0.12)
            for k in keys:
                pyautogui.press(k)
                time.sleep(0.04)
            if order == "after" and text:
                time.sleep(0.08)
                pyautogui.write(text)

            self.countdown_var.set("Done")
            self.status_var.set("Completed successfully")
        except Exception as e:
            self.status_var.set(f"Error: {e}")
        finally:
            self.after(0, lambda: (
                self.start_btn.config(state="normal"),
                self.stop_btn.config(state="disabled")
            ))

    def on_closing(self):
        self._stop_recording()
        self.stop_event.set()
        self.destroy()


# ──────────────────────────────────────────────
# Entry point
# ──────────────────────────────────────────────

if __name__ == "__main__":
    # High-DPI awareness on Windows (optional but recommended)
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass

    app = KeySchedulerApp()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
