"""FastClicker - high-CPS auto clicker for Windows. Made by Toothbrush.
Uses SendInput and batches clicks per tick, so CPS can go far past what
a simple click-sleep loop manages. Hotkey is selectable in the app.
"""
import ctypes
import threading
import time
import tkinter as tk
from ctypes import wintypes
from tkinter import ttk

user32 = ctypes.windll.user32
winmm = ctypes.windll.winmm
ULONG_PTR = ctypes.c_size_t

INPUT_MOUSE = 0
FLAGS = {"Left": (0x0002, 0x0004), "Right": (0x0008, 0x0010)}
VK_ESCAPE = 0x1B
MAX_CPS = 50000
MAX_BATCH = 500  # max click pairs sent per SendInput call


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG),
                ("mouseData", wintypes.DWORD), ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("dwExtraInfo", ULONG_PTR)]


class INPUT_UNION(ctypes.Union):
    _fields_ = [("mi", MOUSEINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("u", INPUT_UNION)]


_cache = {}


def send_clicks(n, button):
    """Send n full clicks (down+up) in a single SendInput call."""
    key = (n, button)
    arr = _cache.get(key)
    if arr is None:
        down, up = FLAGS[button]
        arr = (INPUT * (2 * n))()
        for i in range(n):
            for j, flag in enumerate((down, up)):
                arr[2 * i + j].type = INPUT_MOUSE
                arr[2 * i + j].u.mi.dwFlags = flag
        _cache[key] = arr
    user32.SendInput(2 * n, arr, ctypes.sizeof(INPUT))


MOUSE_NAMES = {0x04: "Middle Mouse", 0x05: "Mouse 4 (Side)", 0x06: "Mouse 5 (Side)"}


def key_name(vk):
    if vk in MOUSE_NAMES:
        return MOUSE_NAMES[vk]
    scan = user32.MapVirtualKeyW(vk, 0)
    buf = ctypes.create_unicode_buffer(64)
    if scan and user32.GetKeyNameTextW(scan << 16, buf, 64):
        return buf.value
    return f"Key {vk}"


def is_down(vk):
    return bool(user32.GetAsyncKeyState(vk) & 0x8000)


class App:
    def __init__(self, root):
        self.root = root
        root.title("FastClicker")
        root.resizable(False, False)
        self.cps = 50
        self.button = "Left"
        self.mode = "Toggle"
        self.vk = 0x75  # F6 by default
        self.listening = False
        self.active = False
        self.running = True

        f = ttk.Frame(root, padding=14)
        f.grid()

        ttk.Label(f, text="Clicks per second").grid(row=0, column=0, sticky="w")
        self.slider = ttk.Scale(f, from_=1, to=MAX_CPS, orient="horizontal", length=240,
                                command=self.on_slider)
        self.slider.set(self.cps)
        self.slider.grid(row=1, column=0, columnspan=2, pady=4)
        self.cps_var = tk.StringVar(value=str(self.cps))
        self.spin = ttk.Spinbox(f, from_=1, to=MAX_CPS, width=7,
                                textvariable=self.cps_var, command=self.on_spin)
        self.spin.bind("<Return>", lambda e: self.on_spin())
        self.spin.bind("<FocusOut>", lambda e: self.on_spin())
        self.spin.grid(row=0, column=1, sticky="e")

        ttk.Label(f, text="Click button").grid(row=2, column=0, sticky="w", pady=(8, 0))
        b = ttk.Combobox(f, values=["Left", "Right"], state="readonly", width=8)
        b.set("Left")
        b.bind("<<ComboboxSelected>>", lambda e: setattr(self, "button", b.get()))
        b.grid(row=2, column=1, sticky="e", pady=(8, 0))

        ttk.Label(f, text="Mode").grid(row=3, column=0, sticky="w", pady=(8, 0))
        m = ttk.Combobox(f, values=["Toggle", "Hold"], state="readonly", width=8)
        m.set("Toggle")
        m.bind("<<ComboboxSelected>>", lambda e: setattr(self, "mode", m.get()))
        m.grid(row=3, column=1, sticky="e", pady=(8, 0))

        ttk.Label(f, text="Keybind").grid(row=4, column=0, sticky="w", pady=(8, 0))
        self.bind_btn = ttk.Button(f, text=key_name(self.vk), width=14,
                                   command=self.start_listening)
        self.bind_btn.grid(row=4, column=1, sticky="e", pady=(8, 0))

        self.status = ttk.Label(f, text="OFF", font=("Segoe UI", 16, "bold"))
        self.status.grid(row=5, column=0, columnspan=2, pady=(12, 0))
        self.hint = ttk.Label(f, text="")
        self.hint.grid(row=6, column=0, columnspan=2)

        ttk.Separator(f).grid(row=7, column=0, columnspan=2, sticky="ew", pady=(10, 4))
        ttk.Label(f, text="Made by Toothbrush", font=("Segoe UI", 9, "italic"),
                  foreground="gray").grid(row=8, column=0, columnspan=2)

        winmm.timeBeginPeriod(1)  # 1ms timer resolution
        threading.Thread(target=self.worker, daemon=True).start()
        self.refresh()
        root.protocol("WM_DELETE_WINDOW", self.close)

    def on_slider(self, v):
        self.cps = max(1, int(float(v)))
        self.cps_var.set(str(self.cps))

    def on_spin(self):
        try:
            v = int(self.cps_var.get())
        except ValueError:
            v = self.cps
        v = max(1, min(MAX_CPS, v))
        self.cps = v
        self.cps_var.set(str(v))
        self.slider.set(v)

    def start_listening(self):
        self.active = False
        self.listening = True

    def refresh(self):
        if self.listening:
            self.bind_btn.config(text="Press a key...")
            self.hint.config(text="Press a key or mouse button (Esc to cancel)")
        else:
            self.bind_btn.config(text=key_name(self.vk))
            verb = "start/stop" if self.mode == "Toggle" else "click while held"
            self.hint.config(text=f"Press {key_name(self.vk)} to {verb}")
        self.status.config(text="ON" if self.active else "OFF",
                           foreground="green" if self.active else "red")
        if self.running:
            self.root.after(100, self.refresh)

    def capture_key(self):
        # Start at VK 4: skips left/right click (the clicker's own output)
        # but allows middle mouse and the two side buttons.
        for vk in range(0x04, 0xFF):
            if is_down(vk):
                if vk != VK_ESCAPE:
                    self.vk = vk
                self.listening = False
                # wait for release so it doesn't instantly trigger
                while is_down(vk) and self.running:
                    time.sleep(0.01)
                return

    def worker(self):
        was_down = False
        last = time.perf_counter()
        carry = 0.0
        while self.running:
            if self.listening:
                self.capture_key()
                was_down = True
                last = time.perf_counter()
                time.sleep(0.01)
                continue

            down = is_down(self.vk)
            if self.mode == "Toggle":
                if down and not was_down:
                    self.active = not self.active
            else:
                self.active = down
            was_down = down

            now = time.perf_counter()
            if self.active:
                due = (now - last) * self.cps + carry
                n = int(due)
                carry = due - n
                while n > 0:
                    chunk = min(n, MAX_BATCH)
                    send_clicks(chunk, self.button)
                    n -= chunk
            else:
                carry = 0.0
            last = now
            time.sleep(0.001)

    def close(self):
        self.running = False
        self.active = False
        winmm.timeEndPeriod(1)
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
