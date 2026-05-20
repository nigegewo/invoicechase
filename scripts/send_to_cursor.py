import pyperclip
import subprocess
import time

# Copy Cursor tasks to clipboard
with open(r"D:\aimas\invoicechase\CURSOR_TASKS.md", "r", encoding="utf-8") as f:
    prompt = f.read()

pyperclip.copy(prompt)
print(f"Copied {len(prompt)} chars to clipboard")

# Activate Cursor window and paste
ps_cmd = '''
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;using System.Runtime.InteropServices;
public class WinAPI {
[DllImport("user32.dll")]public static extern bool SetForegroundWindow(IntPtr h);
[DllImport("user32.dll")]public static extern IntPtr FindWindow(string c,string w);
}
"@
$h = [WinAPI]::FindWindow("Chrome_WidgetWin_1", $null)
# Try to find Cursor window
$windows = [WinAPI]::FindWindow($null, "Cursor")
if ($windows -eq [IntPtr]::Zero) {
    # Try partial match
    Write-Host "Searching for Cursor window..."
    # Just try to set foreground to any Electron app with Cursor
}
Write-Host "Window handle: $h"
[WinAPI]::SetForegroundWindow($h)
Start-Sleep 2
[System.Windows.Forms.SendKeys]::SendWait('^v')
Write-Host "Pasted"
'''

subprocess.run(['powershell', '-Command', ps_cmd], timeout=10)
print("Done")
