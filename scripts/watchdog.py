"""
Watchdog: monitors Cursor project for changes, auto-clicks Run when stuck.
Run this in background. Checks every 20 seconds.
"""
import ctypes, ctypes.wintypes, time, os, sys

PROJECT = r"D:\aimas\invoicechase"
CHECK_INTERVAL = 20  # seconds
STUCK_THRESHOLD = 40  # seconds without new files = probably stuck

user32 = ctypes.windll.user32
HWND_TOPMOST, SWP_NOMOVE, SWP_NOSIZE = -1, 0x0002, 0x0001

def find_cursor():
    hwnd = None
    def enum_cb(h, _):
        nonlocal hwnd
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
    return hwnd

def click_run():
    hwnd = find_cursor()
    if not hwnd: return False
    rect = ctypes.wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    w, h = rect.right - rect.left, rect.bottom - rect.top
    click_x = rect.left + int(w * 0.96)
    click_y = rect.top + int(h * 0.72)
    
    user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE)
    time.sleep(0.1)
    user32.SetWindowPos(hwnd, -2, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE)
    time.sleep(0.1)
    user32.SetCursorPos(click_x, click_y)
    time.sleep(0.05)
    user32.mouse_event(0x0002, 0, 0, 0, 0)
    time.sleep(0.03)
    user32.mouse_event(0x0004, 0, 0, 0, 0)
    return True

def get_latest_file_time():
    """Get mtime of newest non-node_modules file."""
    latest = 0
    for root, dirs, files in os.walk(PROJECT):
        if 'node_modules' in root or '.git' in root:
            continue
        for f in files:
            try:
                mtime = os.path.getmtime(os.path.join(root, f))
                if mtime > latest:
                    latest = mtime
            except:
                pass
    return latest

print(f"[Watchdog] Monitoring {PROJECT}")
print(f"[Watchdog] Check interval: {CHECK_INTERVAL}s, stuck threshold: {STUCK_THRESHOLD}s")

last_change = get_latest_file_time()
click_count = 0

while True:
    time.sleep(CHECK_INTERVAL)
    now = time.time()
    current_latest = get_latest_file_time()
    
    elapsed = now - max(last_change, current_latest)
    
    if current_latest > last_change:
        # New files appeared!
        print(f"[Watchdog] ✅ Activity detected (+{elapsed:.0f}s since last check)")
        last_change = current_latest
        click_count = 0
    elif elapsed > STUCK_THRESHOLD and click_count < 3:
        # Probably stuck
        print(f"[Watchdog] ⚠️ No activity for {elapsed:.0f}s — clicking Run (attempt {click_count+1})")
        if click_run():
            click_count += 1
            last_change = time.time()  # reset timer after click
    # else: normal waiting
