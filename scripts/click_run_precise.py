"""Click the detected Run button using screenshot coordinates."""
import ctypes
import ctypes.wintypes
import time

user32 = ctypes.windll.user32

# Find Cursor window
windows = []
def enum_callback(hwnd, lparam):
    if user32.IsWindowVisible(hwnd):
        text = ctypes.create_unicode_buffer(256)
        user32.GetWindowTextW(hwnd, text, 256)
        if "Cursor" in text.value:
            rect = ctypes.wintypes.RECT()
            if user32.GetWindowRect(hwnd, ctypes.byref(rect)):
                if rect.right - rect.left > 500:
                    windows.append((hwnd, rect.left, rect.top, rect.right-rect.left, rect.bottom-rect.top))
    return True
WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_int, ctypes.c_int)
user32.EnumWindows(WNDENUMPROC(enum_callback), 0)
if not windows: print("No Cursor"); exit(1)
hwnd, wx, wy, ww, wh = windows[0]
print(f"Cursor: ({wx},{wy}) {ww}x{wh}")

# Screenshot was 1275x796, blue button at (1224, 572)
# Map to screen coords: scale if needed
screenshot_w = 1275
screenshot_h = 796
blue_x = 1224
blue_y = 572

scale_x = ww / screenshot_w
scale_y = wh / screenshot_h
click_x = wx + int(blue_x * scale_x)
click_y = wy + int(blue_y * scale_y)
print(f"Clicking at screen ({click_x}, {click_y})")

# Activate window
HWND_TOPMOST = -1
SWP_NOMOVE = 0x0002
SWP_NOSIZE = 0x0001
user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE)
time.sleep(0.3)
user32.SetWindowPos(hwnd, -2, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE)
time.sleep(0.3)

# Move mouse and click
user32.SetCursorPos(click_x, click_y)
time.sleep(0.2)
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
time.sleep(0.05)
user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
print("Clicked!")
