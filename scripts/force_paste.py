"""
Auto-paste to Cursor — bypass Windows foreground restriction using
SendInput + SetWindowPos.
"""
import ctypes
import ctypes.wintypes
import time
import pyperclip
import subprocess

# Load prompt
with open(r"D:\aimas\invoicechase\CURSOR_TASKS.md", "r", encoding="utf-8") as f:
    prompt = f.read()
pyperclip.copy(prompt)
print(f"[1/4] Prompt ({len(prompt)} chars) copied to clipboard")

# Windows API
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

# Find Cursor window — try multiple strategies
HWND_TOPMOST = -1
SWP_NOMOVE = 0x0002
SWP_NOSIZE = 0x0001
SW_SHOW = 5

def find_cursor_window():
    """Find Cursor's main window"""
    windows = []
    
    def enum_callback(hwnd, lparam):
        if user32.IsWindowVisible(hwnd):
            text = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(hwnd, text, 256)
            title = text.value
            if title and ("Cursor" in title or "invoicechase" in title.lower()):
                class_buf = ctypes.create_unicode_buffer(256)
                user32.GetClassNameW(hwnd, class_buf, 256)
                windows.append((hwnd, title, class_buf.value))
        return True
    
    WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_int, ctypes.c_int)
    user32.EnumWindows(WNDENUMPROC(enum_callback), 0)
    
    # Prefer the main Cursor window (larger, has title)
    for hwnd, title, cls in windows:
        rect = ctypes.wintypes.RECT()
        if user32.GetWindowRect(hwnd, ctypes.byref(rect)):
            w = rect.right - rect.left
            h = rect.bottom - rect.top
            if w > 500 and h > 300:  # Main window
                return hwnd, title
    return (windows[0] if windows else (None, None))[:2] if windows else (None, None)

hwnd, title = find_cursor_window()
if not hwnd:
    print("Cursor window not found. Is Cursor open?")
    exit(1)
print(f"[2/4] Found Cursor: {title} (hwnd={hwnd})")

# Bring to top using SetWindowPos (bypasses foreground restriction)
user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE)
time.sleep(0.5)
user32.ShowWindow(hwnd, SW_SHOW)
time.sleep(0.5)
# Remove topmost flag
user32.SetWindowPos(hwnd, -2, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE)
time.sleep(0.5)
print(f"[3/4] Window activated")

# Use SendInput for Ctrl+V (lower level than SendKeys, may bypass restrictions)
VK_CONTROL = 0x11
VK_V = 0x56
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

def press_key(vk):
    inp = INPUT(INPUT_KEYBOARD, INPUT_UNION(ki=KEYBDINPUT(vk, 0, 0, 0, None)))
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(inp))

def release_key(vk):
    inp = INPUT(INPUT_KEYBOARD, INPUT_UNION(ki=KEYBDINPUT(vk, 0, KEYEVENTF_KEYUP, 0, None)))
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(inp))

def send_ctrl_v():
    press_key(VK_CONTROL)
    time.sleep(0.05)
    press_key(VK_V)
    time.sleep(0.05)
    release_key(VK_V)
    time.sleep(0.05)
    release_key(VK_CONTROL)
    time.sleep(1)

# Send Ctrl+V
user32.SetForegroundWindow(hwnd)
time.sleep(0.5)
send_ctrl_v()
print(f"[4/4] Ctrl+V sent to Cursor!")

# Send Enter
time.sleep(0.5)
press_key(VK_RETURN)
release_key(VK_RETURN)
print("Enter sent — Cursor should start executing!")
