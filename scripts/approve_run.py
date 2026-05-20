"""Send Enter key to Cursor window to approve terminal command."""
import ctypes
import ctypes.wintypes
import time

user32 = ctypes.windll.user32

HWND_TOPMOST = -1
SWP_NOMOVE = 0x0002
SWP_NOSIZE = 0x0001

# Find Cursor window
windows = []
def enum_callback(hwnd, lparam):
    if user32.IsWindowVisible(hwnd):
        text = ctypes.create_unicode_buffer(256)
        user32.GetWindowTextW(hwnd, text, 256)
        title = text.value
        if title and "Cursor" in title:
            rect = ctypes.wintypes.RECT()
            if user32.GetWindowRect(hwnd, ctypes.byref(rect)):
                w = rect.right - rect.left
                if w > 500:
                    windows.append((hwnd, title, w))
    return True

WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_int, ctypes.c_int)
user32.EnumWindows(WNDENUMPROC(enum_callback), 0)

if not windows:
    print("No Cursor window found")
    exit(1)

hwnd, title, w = windows[0]
print(f"Found Cursor: {title} ({w}px)")

# Bring to top
user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE)
time.sleep(0.3)
user32.SetWindowPos(hwnd, -2, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE)
time.sleep(0.3)
user32.SetForegroundWindow(hwnd)
time.sleep(0.3)

# Send Enter
VK_RETURN = 0x0D
KEYEVENTF_KEYUP = 0x0002
INPUT_KEYBOARD = 1

class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", ctypes.wintypes.WORD),
        ("wScan", ctypes.wintypes.WORD),
        ("dwFlags", ctypes.wintypes.DWORD),
        ("time", ctypes.wintypes.DWORD),
        ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))
    ]

class INPUT_UNION(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT)]

class INPUT(ctypes.Structure):
    _fields_ = [("type", ctypes.wintypes.DWORD), ("union", INPUT_UNION)]

# Press and release Enter
inp_down = INPUT(INPUT_KEYBOARD, INPUT_UNION(ki=KEYBDINPUT(VK_RETURN, 0, 0, 0, None)))
inp_up = INPUT(INPUT_KEYBOARD, INPUT_UNION(ki=KEYBDINPUT(VK_RETURN, 0, KEYEVENTF_KEYUP, 0, None)))
user32.SendInput(1, ctypes.byref(inp_down), ctypes.sizeof(inp_down))
time.sleep(0.05)
user32.SendInput(1, ctypes.byref(inp_up), ctypes.sizeof(inp_up))

print("Enter sent! Cursor should continue.")
