"""Analyze Cursor screenshot to find Run button position."""
from PIL import Image
import os

img_path = r"C:\Users\ahao\AppData\Local\hermes\images\clip_20260520_153020_3.png"
img = Image.open(img_path)
w, h = img.size
print(f"Image size: {w}x{h}")

# Convert to RGB
rgb = img.convert("RGB")
pixels = rgb.load()

# Look for blue/green buttons (Cursor uses blue accent ~#2563eb or #0078d4)
# Scan bottom 30% of the screen
bottom_start = int(h * 0.7)

# Find regions with blue-ish pixels
blue_regions = []
for y in range(bottom_start, h, 3):
    for x in range(0, w, 3):
        r, g, b_val = pixels[x, y]
        # Blue button detection: blue dominant, medium brightness
        if b_val > 150 and b_val > r * 1.3 and b_val > g * 1.2:
            blue_regions.append((x, y, r, g, b_val))

print(f"Found {len(blue_regions)} blue-ish pixels in bottom area")

# Cluster nearby pixels
if blue_regions:
    from collections import defaultdict
    clusters = defaultdict(list)
    for x, y, r, g, b in blue_regions:
        # Cluster by approximate position (50px radius)
        cx = (x // 50) * 50
        cy = (y // 50) * 50
        clusters[(cx, cy)].append((x, y))
    
    # Sort clusters by size
    sorted_clusters = sorted(clusters.items(), key=lambda kv: len(kv[1]), reverse=True)
    
    print("\nTop blue regions (likely buttons):")
    for i, ((cx, cy), pts) in enumerate(sorted_clusters[:5]):
        avg_x = sum(p[0] for p in pts) / len(pts)
        avg_y = sum(p[1] for p in pts) / len(pts)
        print(f"  Region {i+1}: center=({avg_x:.0f}, {avg_y:.0f}), size={len(pts)}px")

# Also look for green buttons (some themes use green for Run)
green_regions = []
for y in range(bottom_start, h, 3):
    for x in range(0, w, 3):
        r, g, b_val = pixels[x, y]
        if g > 120 and g > r * 1.3 and g > b_val * 1.2:
            green_regions.append((x, y))

if green_regions:
    gc = defaultdict(list)
    for x, y in green_regions:
        cx = (x // 50) * 50
        cy = (y // 50) * 50
        gc[(cx, cy)].append((x, y))
    sorted_gc = sorted(gc.items(), key=lambda kv: len(kv[1]), reverse=True)
    print(f"\nTop green regions ({len(green_regions)} total pixels):")
    for i, ((cx, cy), pts) in enumerate(sorted_gc[:5]):
        avg_x = sum(p[0] for p in pts) / len(pts)
        avg_y = sum(p[1] for p in pts) / len(pts)
        print(f"  Region {i+1}: center=({avg_x:.0f}, {avg_y:.0f}), size={len(pts)}px")

# Also print overall color histogram for bottom area
print(f"\nImage bottom area analysis complete.")
print(f"Window size: {w}x{h}")
print(f"Searched area: y={bottom_start} to {h}")
