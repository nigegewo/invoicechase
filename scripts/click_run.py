"""Auto-click Cursor's Run button. Position calibrated from screenshot analysis.
Usage: python click_run.py
Can be called repeatedly — safe to click even if button isn't visible."""
import ctypes, ctypes.wintypes, time, sys

user32 = ctypes.windll.user32
HWND_TOPMOST, SWP_NOMOVE, SWP_NOSIZE = -1, 0x0002, 0x0001

# Find Cursor window
hwnd = None
def enum_cb(h, _):
    global hwnd
    if user32.IsWindowVisible(h):
        t = ctypes.create_unicode_buffer(256)
        user32.GetWindowTextW(h, t, 256)
        if "Cursor" in t.value:
            r = ctypes.wintypes.RECT()
            if user32.GetWindowRect(h, ctypes.byref(r)) and r.right-r.left > 500:
                hwnd = h; return False
    return True
WEP = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_int, ctypes.c_int)
user32.EnumWindows(WEP(enum_cb), 0)

if not hwnd:
    print("Cursor not found")
    sys.exit(0)

rect = ctypes.wintypes.RECT()
user32.GetWindowRect(hwnd, ctypes.byref(rect))
w, h = rect.right - rect.left, rect.bottom - rect.top

# Run button position (calibrated from screenshot 2026-05-20)
# Located at ~96% from left, ~72% from top of Cursor window
rel_x, rel_y = 0.96, 0.72
click_x = rect.left + int(w * rel_x)
click_y = rect.top + int(h * rel_y)

# Activate + click
user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE)
time.sleep(0.2)
user32.SetWindowPos(hwnd, -2, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE)
time.sleep(0.2)
user32.SetCursorPos(click_x, click_y)
time.sleep(0.1)
user32.mouse_event(0x0002, 0, 0, 0, 0)  # down
time.sleep(0.03)
user32.mouse_event(0x0004, 0, 0, 0, 0)  # up
print(f"Clicked Run at ({click_x},{click_y})")
