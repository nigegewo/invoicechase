"""Use UI Automation to find and click Cursor's Run button."""
import uiautomation as auto
import time

# Find Cursor window
cursor = auto.WindowControl(searchDepth=1, Name="Cursor")
if not cursor.Exists():
    # Try partial match
    cursor = auto.WindowControl(searchDepth=1, SubName="Cursor")
if not cursor.Exists():
    print("Cursor window not found via UIA")
    exit(1)

print(f"Found: {cursor.Name}")

# Set focus
cursor.SetFocus()
time.sleep(0.5)

# Search for "Run" button — try multiple depths
def find_button(parent, text, depth=5):
    """Recursively search for a button containing text."""
    if depth <= 0:
        return None
    children = parent.GetChildren()
    for child in children:
        try:
            name = child.Name or ""
            ctype = child.ControlTypeName
            if "button" in ctype.lower() and text.lower() in name.lower():
                return child
        except:
            pass
    for child in children:
        try:
            result = find_button(child, text, depth - 1)
            if result:
                return result
        except:
            pass
    return None

btn = find_button(cursor, "Run", 6)
if btn:
    print(f"Found button: '{btn.Name}' at {btn.BoundingRectangle}")
    btn.Click()
    print("Clicked!")
else:
    # Try "Allow" or "Continue" as alternatives
    for alt in ["Allow", "Continue", "Yes", "Execute"]:
        btn = find_button(cursor, alt, 6)
        if btn:
            print(f"Found '{btn.Name}' — clicking")
            btn.Click()
            break
    else:
        # Last resort: dump all buttons
        print("Could not find Run/Allow button. Dumping all buttons:")
        def dump_buttons(parent, depth=4):
            if depth <= 0: return
            for child in parent.GetChildren():
                try:
                    if "button" in (child.ControlTypeName or "").lower():
                        print(f"  BUTTON: '{child.Name}' at {child.BoundingRectangle}")
                except: pass
                dump_buttons(child, depth-1)
        dump_buttons(cursor, 5)
