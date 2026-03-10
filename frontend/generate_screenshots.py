#!/usr/bin/env python3
"""
Generate 5 polished App Store screenshots for sketch2stl iOS app.
iPhone 15 Pro Max 6.7" — 1290 x 2796 pixels.
"""

from PIL import Image, ImageDraw, ImageFont
import math
import os

# ── Dimensions ──────────────────────────────────────────────
W, H = 1290, 2796
SAFE_TOP = 59 * 3  # 177px  (status bar area)
SAFE_BOT = 34 * 3  # 102px
NAV_H = 44 * 3     # 132px
TAB_H = 50 * 3 + SAFE_BOT  # 252px (tab bar + safe area)
STATUS_H = SAFE_TOP

# ── Theme Colors ────────────────────────────────────────────
BG        = "#1A1410"
CARD      = "#2A2118"
BORDER    = "#3D3228"
ACCENT    = "#D4A574"
ACCENT_DK = "#B88A5E"
TXT_PRI   = "#F5F1ED"
TXT_SEC   = "#CAB8A8"
TXT_MUT   = "#8B7D73"

# Drawing palette colors
PAL_BLACK  = "#1C1C1E"
PAL_RED    = "#FF3B30"
PAL_BLUE   = "#007AFF"
PAL_GREEN  = "#34C759"
PAL_ORANGE = "#FF9500"
PAL_PURPLE = "#AF52DE"
PAL_YELLOW = "#FFCC00"
PAL_BROWN  = "#A2845E"
PAL_WHITE  = "#F5F5F5"
PALETTE_COLORS = [PAL_BLACK, PAL_RED, PAL_BLUE, PAL_GREEN, PAL_ORANGE, PAL_PURPLE, PAL_YELLOW, PAL_BROWN, PAL_WHITE]
PALETTE_NAMES  = ["Black", "Red", "Blue", "Green", "Orange", "Purple", "Yellow", "Brown", "White"]

OUT_DIR = "/Users/jingyang/Claude_code_projects/2Dto3D/frontend/screenshots"

# ── Fonts ───────────────────────────────────────────────────
def load_font(size, bold=False, index=0):
    """Load the best available sans-serif font."""
    try:
        if bold:
            return ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", size)
        else:
            return ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", size, index=0)
    except:
        return ImageFont.truetype("/System/Library/Fonts/Geneva.ttf", size)

FONT_NAV   = load_font(54, bold=True)
FONT_TITLE = load_font(48, bold=True)
FONT_BODY  = load_font(42)
FONT_BODY_B = load_font(42, bold=True)
FONT_SM    = load_font(36)
FONT_SM_B  = load_font(36, bold=True)
FONT_XS    = load_font(30)
FONT_XXS   = load_font(24)
FONT_TAB   = load_font(30)
FONT_STATUS = load_font(36, bold=True)
FONT_BIG   = load_font(60, bold=True)
FONT_SECTION = load_font(33, bold=True)


# ── Helpers ─────────────────────────────────────────────────
def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def hex_to_rgba(h, a=255):
    return hex_to_rgb(h) + (a,)

def rounded_rect(draw, xy, radius, fill=None, outline=None, width=1):
    """Draw a rounded rectangle."""
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)

def draw_status_bar(draw):
    """Draw an iOS-style status bar at the top."""
    y = 48
    # Time "9:41"
    draw.text((W // 2, y), "9:41", fill=TXT_PRI, font=FONT_STATUS, anchor="mt")

    # Left: signal dots
    sx = 120
    for i in range(4):
        r = 8
        fy = y + 8
        draw.ellipse([sx + i * 24, fy, sx + i * 24 + 2 * r, fy + 2 * r], fill=TXT_PRI)

    # Right side: battery
    bx = W - 180
    by = y + 2
    bw, bh = 72, 30
    rounded_rect(draw, [bx, by, bx + bw, by + bh], radius=6, outline=TXT_PRI, width=3)
    # battery fill
    fill_w = int(bw * 0.75)
    rounded_rect(draw, [bx + 4, by + 4, bx + 4 + fill_w, by + bh - 4], radius=3, fill=TXT_PRI)
    # battery nub
    draw.rounded_rectangle([bx + bw + 2, by + 8, bx + bw + 8, by + bh - 8], radius=2, fill=TXT_PRI)

    # Wi-Fi icon (simplified)
    wx = bx - 70
    wy = y + 4
    # Simple 3-arc wifi
    for i, sz in enumerate([24, 17, 10]):
        arc_box = [wx - sz, wy - sz + 20, wx + sz, wy + sz + 20]
        draw.arc(arc_box, start=225, end=315, fill=TXT_PRI, width=4)
    draw.ellipse([wx - 4, wy + 18, wx + 4, wy + 26], fill=TXT_PRI)

    # Cellular bars
    cx = sx + 130
    for i in range(4):
        bar_h = 10 + i * 7
        bx_ = cx + i * 16
        draw.rectangle([bx_, y + 30 - bar_h, bx_ + 10, y + 30], fill=TXT_PRI)


def draw_nav_bar(draw, title):
    """Draw the navigation bar below the status bar."""
    nav_y = STATUS_H
    # Nav background
    draw.rectangle([0, nav_y, W, nav_y + NAV_H], fill=BG)
    # Bottom border
    draw.line([0, nav_y + NAV_H, W, nav_y + NAV_H], fill=BORDER, width=2)
    # Title
    draw.text((W // 2, nav_y + NAV_H // 2), title, fill=ACCENT, font=FONT_NAV, anchor="mm")


def draw_tab_bar(draw, active_index=0):
    """Draw the bottom tab bar. active_index: 0=Draw, 1=Convert, 2=Preview."""
    tab_y = H - TAB_H
    # Background
    draw.rectangle([0, tab_y, W, H], fill=CARD)
    # Top border
    draw.line([0, tab_y, W, tab_y], fill=BORDER, width=2)

    tabs = ["Draw", "Convert", "Preview"]
    icons = ["pencil", "gear", "cube"]
    tab_w = W // 3

    for i, (label, icon) in enumerate(zip(tabs, icons)):
        cx = i * tab_w + tab_w // 2
        color = ACCENT if i == active_index else TXT_MUT

        # Icon area
        iy = tab_y + 30
        _draw_tab_icon(draw, icon, cx, iy, color)

        # Label
        draw.text((cx, iy + 72), label, fill=color, font=FONT_XS, anchor="mt")


def _draw_tab_icon(draw, icon, cx, cy, color):
    """Draw simplified tab bar icons."""
    if icon == "pencil":
        # Pencil icon
        pts = [(cx - 24, cy + 48), (cx + 24, cy), (cx + 36, cy + 12), (cx - 12, cy + 60)]
        draw.polygon(pts, fill=color)
        # Tip
        draw.polygon([(cx - 24, cy + 48), (cx - 30, cy + 66), (cx - 12, cy + 60)], fill=color)
    elif icon == "gear":
        # Gear icon — circle with notches
        r = 28
        draw.ellipse([cx - r, cy + 16 - r, cx + r, cy + 16 + r], outline=color, width=6)
        draw.ellipse([cx - 12, cy + 4, cx + 12, cy + 28], fill=color)
        # Teeth
        for angle in range(0, 360, 45):
            rad = math.radians(angle)
            tx = cx + int((r + 10) * math.cos(rad))
            ty = cy + 16 + int((r + 10) * math.sin(rad))
            draw.ellipse([tx - 7, ty - 7, tx + 7, ty + 7], fill=color)
    elif icon == "cube":
        # 3D cube icon
        s = 24
        # Front face
        front = [(cx - s, cy + 8), (cx + s, cy + 8), (cx + s, cy + 8 + 2 * s), (cx - s, cy + 8 + 2 * s)]
        draw.polygon(front, outline=color, fill=None)
        draw.line([cx - s, cy + 8, cx - s, cy + 8 + 2 * s], fill=color, width=4)
        draw.line([cx + s, cy + 8, cx + s, cy + 8 + 2 * s], fill=color, width=4)
        draw.line([cx - s, cy + 8 + 2 * s, cx + s, cy + 8 + 2 * s], fill=color, width=4)
        # Top face
        draw.line([cx - s, cy + 8, cx - s + 14, cy - 6], fill=color, width=4)
        draw.line([cx + s, cy + 8, cx + s + 14, cy - 6], fill=color, width=4)
        draw.line([cx - s + 14, cy - 6, cx + s + 14, cy - 6], fill=color, width=4)
        # Right face
        draw.line([cx + s, cy + 8 + 2 * s, cx + s + 14, cy + 8 + 2 * s - 14], fill=color, width=4)
        draw.line([cx + s + 14, cy - 6, cx + s + 14, cy + 8 + 2 * s - 14], fill=color, width=4)


def content_area():
    """Return (top, bottom) of the usable content area."""
    return STATUS_H + NAV_H, H - TAB_H


def new_image():
    img = Image.new("RGB", (W, H), BG)
    return img, ImageDraw.Draw(img)


# ── Drawing helpers ─────────────────────────────────────────
def draw_house_on_canvas(draw, cx, cy, cw, ch):
    """Draw a simple house scene on the canvas area."""
    # Ground / grass
    grass_y = cy + int(ch * 0.72)
    draw.rectangle([cx, grass_y, cx + cw, cy + ch], fill="#2D5A1E")
    # Grass blades
    for i in range(0, cw, 18):
        gx = cx + i
        draw.line([gx, grass_y, gx + 5, grass_y - 20], fill="#34C759", width=3)
        draw.line([gx + 9, grass_y, gx + 14, grass_y - 14], fill="#34C759", width=3)

    # House body
    hx = cx + int(cw * 0.25)
    hw = int(cw * 0.5)
    hy = cy + int(ch * 0.35)
    hh = grass_y - hy
    draw.rectangle([hx, hy, hx + hw, grass_y], outline="#1C1C1E", fill=None, width=7)

    # Roof (triangle)
    roof_peak_x = hx + hw // 2
    roof_peak_y = cy + int(ch * 0.15)
    roof_pts = [(hx - 30, hy), (hx + hw + 30, hy), (roof_peak_x, roof_peak_y)]
    draw.polygon(roof_pts, outline="#1C1C1E", fill=None)
    draw.line([roof_pts[0], roof_pts[2]], fill="#1C1C1E", width=7)
    draw.line([roof_pts[1], roof_pts[2]], fill="#1C1C1E", width=7)
    draw.line([roof_pts[0], roof_pts[1]], fill="#1C1C1E", width=7)

    # Chimney (RED)
    chim_x = hx + int(hw * 0.7)
    chim_w = 40
    chim_top = roof_peak_y - 10
    chim_bot = hy - int(hh * 0.2)
    draw.rectangle([chim_x, chim_top, chim_x + chim_w, chim_bot], fill="#FF3B30", outline="#CC2F26", width=3)
    # Smoke
    for si in range(3):
        sx = chim_x + chim_w // 2 + si * 8
        sy = chim_top - 20 - si * 25
        draw.ellipse([sx - 10, sy - 10, sx + 10, sy + 10], fill="#8B7D73")

    # Door
    dx = hx + hw // 2 - 30
    dw = 60
    dy = grass_y - int(hh * 0.55)
    draw.rectangle([dx, dy, dx + dw, grass_y], outline="#1C1C1E", fill=None, width=6)
    # Doorknob
    draw.ellipse([dx + dw - 20, dy + int((grass_y - dy) / 2) - 6, dx + dw - 8, dy + int((grass_y - dy) / 2) + 6], fill="#1C1C1E")

    # Windows
    win_sz = 50
    # Left window
    lwx = hx + int(hw * 0.15)
    lwy = hy + int(hh * 0.2)
    draw.rectangle([lwx, lwy, lwx + win_sz, lwy + win_sz], outline="#1C1C1E", fill=None, width=5)
    draw.line([lwx, lwy + win_sz // 2, lwx + win_sz, lwy + win_sz // 2], fill="#1C1C1E", width=4)
    draw.line([lwx + win_sz // 2, lwy, lwx + win_sz // 2, lwy + win_sz], fill="#1C1C1E", width=4)

    # Right window
    rwx = hx + int(hw * 0.7)
    draw.rectangle([rwx, lwy, rwx + win_sz, lwy + win_sz], outline="#1C1C1E", fill=None, width=5)
    draw.line([rwx, lwy + win_sz // 2, rwx + win_sz, lwy + win_sz // 2], fill="#1C1C1E", width=4)
    draw.line([rwx + win_sz // 2, lwy, rwx + win_sz // 2, lwy + win_sz], fill="#1C1C1E", width=4)

    # Sun
    sun_cx = cx + int(cw * 0.85)
    sun_cy = cy + int(ch * 0.1)
    draw.ellipse([sun_cx - 35, sun_cy - 35, sun_cx + 35, sun_cy + 35], fill="#FFCC00")
    for angle in range(0, 360, 30):
        rad = math.radians(angle)
        lx1 = sun_cx + int(42 * math.cos(rad))
        ly1 = sun_cy + int(42 * math.sin(rad))
        lx2 = sun_cx + int(58 * math.cos(rad))
        ly2 = sun_cy + int(58 * math.sin(rad))
        draw.line([lx1, ly1, lx2, ly2], fill="#FFCC00", width=4)


def draw_colorful_strokes(draw, cx, cy, cw, ch):
    """Draw colorful abstract strokes on canvas."""
    import random
    random.seed(42)

    # Red wavy strokes
    pts = []
    for i in range(0, cw, 12):
        x = cx + i
        y = cy + int(ch * 0.25) + int(50 * math.sin(i * 0.02))
        pts.append((x, y))
    if len(pts) > 1:
        for j in range(len(pts) - 1):
            draw.line([pts[j], pts[j + 1]], fill="#FF3B30", width=10)

    # Blue spiral
    scx, scy = cx + int(cw * 0.6), cy + int(ch * 0.5)
    for i in range(0, 720, 5):
        r = 20 + i * 0.15
        rad = math.radians(i)
        x1 = scx + int(r * math.cos(rad))
        y1 = scy + int(r * math.sin(rad))
        r2 = 20 + (i + 5) * 0.15
        rad2 = math.radians(i + 5)
        x2 = scx + int(r2 * math.cos(rad2))
        y2 = scy + int(r2 * math.sin(rad2))
        draw.line([x1, y1, x2, y2], fill="#007AFF", width=8)

    # Green zigzag
    pts2 = []
    for i in range(8):
        x = cx + int(cw * 0.1) + i * int(cw * 0.1)
        y = cy + int(ch * 0.65) + (40 if i % 2 == 0 else -40)
        pts2.append((x, y))
    for j in range(len(pts2) - 1):
        draw.line([pts2[j], pts2[j + 1]], fill="#34C759", width=9)

    # Red circles
    for _ in range(5):
        rx = cx + random.randint(int(cw * 0.05), int(cw * 0.4))
        ry = cy + random.randint(int(ch * 0.35), int(ch * 0.75))
        rr = random.randint(20, 50)
        draw.ellipse([rx - rr, ry - rr, rx + rr, ry + rr], outline="#FF3B30", width=7)

    # Blue hatching
    for i in range(12):
        bx = cx + int(cw * 0.15) + i * 20
        by1 = cy + int(ch * 0.4)
        by2 = by1 + random.randint(40, 100)
        draw.line([bx, by1, bx + 10, by2], fill="#007AFF", width=5)

    # Large red stroke across
    pts3 = []
    for i in range(0, int(cw * 0.8), 8):
        x = cx + int(cw * 0.1) + i
        y = cy + int(ch * 0.15) + int(30 * math.sin(i * 0.015)) + int(i * 0.3)
        pts3.append((x, y))
    for j in range(len(pts3) - 1):
        draw.line([pts3[j], pts3[j + 1]], fill="#FF3B30", width=12)


def draw_cat_silhouette(draw, cx, cy, cw, ch):
    """Draw a simple cat silhouette as if uploaded."""
    # Body
    bcx = cx + cw // 2
    bcy = cy + int(ch * 0.55)
    bw = int(cw * 0.28)
    bh = int(ch * 0.28)
    draw.ellipse([bcx - bw, bcy - bh, bcx + bw, bcy + bh], fill="#3D3228")

    # Head
    hcx = bcx
    hcy = bcy - bh - int(bh * 0.4)
    hr = int(bw * 0.6)
    draw.ellipse([hcx - hr, hcy - hr, hcx + hr, hcy + hr], fill="#3D3228")

    # Ears (triangles)
    ear_h = int(hr * 0.9)
    ear_w = int(hr * 0.5)
    # Left ear
    draw.polygon([
        (hcx - hr + 10, hcy - hr + 20),
        (hcx - hr + ear_w + 20, hcy - hr + 15),
        (hcx - hr - 5, hcy - hr - ear_h + 10)
    ], fill="#3D3228")
    # Right ear
    draw.polygon([
        (hcx + hr - 10, hcy - hr + 20),
        (hcx + hr - ear_w - 20, hcy - hr + 15),
        (hcx + hr + 5, hcy - hr - ear_h + 10)
    ], fill="#3D3228")

    # Eyes
    ey = hcy - 5
    draw.ellipse([hcx - 30, ey - 12, hcx - 10, ey + 12], fill="#34C759")
    draw.ellipse([hcx + 10, ey - 12, hcx + 30, ey + 12], fill="#34C759")
    # Pupils
    draw.ellipse([hcx - 23, ey - 6, hcx - 17, ey + 6], fill="#1C1C1E")
    draw.ellipse([hcx + 17, ey - 6, hcx + 23, ey + 6], fill="#1C1C1E")

    # Nose
    draw.polygon([(hcx, hcy + 10), (hcx - 8, hcy + 20), (hcx + 8, hcy + 20)], fill="#FF9999")

    # Whiskers
    for sign in [-1, 1]:
        for dy_off in [-8, 0, 8]:
            wx = hcx + sign * hr
            wy = hcy + 15 + dy_off
            draw.line([hcx + sign * 15, hcy + 15, wx + sign * 30, wy], fill="#8B7D73", width=3)

    # Tail
    tail_pts = []
    for t in range(0, 100, 3):
        tx = bcx + bw - 20 + t * 1.5
        ty = bcy + int(30 * math.sin(t * 0.06))
        tail_pts.append((tx, ty))
    for j in range(len(tail_pts) - 1):
        draw.line([tail_pts[j], tail_pts[j + 1]], fill="#3D3228", width=12)

    # Legs
    for lx_off in [-bw + 30, -bw + 70, bw - 70, bw - 30]:
        lx = bcx + lx_off
        ly = bcy + bh - 10
        draw.rectangle([lx - 14, ly, lx + 14, ly + 80], fill="#3D3228")
        # Paws
        draw.ellipse([lx - 18, ly + 70, lx + 18, ly + 95], fill="#3D3228")


def draw_palette_row(draw, y, selected_index=0, show_label=True):
    """Draw the color palette row."""
    n = len(PALETTE_COLORS)
    dot_r = 36
    spacing = (W - 120) // n
    start_x = 60 + spacing // 2

    if show_label:
        draw.text((60, y - 50), "Color", fill=TXT_SEC, font=FONT_SM)

    for i, color in enumerate(PALETTE_COLORS):
        cx_ = start_x + i * spacing
        cy_ = y + dot_r + 10
        # Selection ring
        if i == selected_index:
            draw.ellipse([cx_ - dot_r - 8, cy_ - dot_r - 8, cx_ + dot_r + 8, cy_ + dot_r + 8],
                         outline=color if color != PAL_BLACK else ACCENT, width=6)
        # Color dot
        draw.ellipse([cx_ - dot_r, cy_ - dot_r, cx_ + dot_r, cy_ + dot_r], fill=color,
                     outline=BORDER if color == PAL_BLACK else None, width=2)


def draw_segmented_control(draw, y, labels, selected=0):
    """Draw an iOS segmented control."""
    seg_w = 360
    seg_h = 90
    sx = W // 2 - seg_w // 2
    # Background
    rounded_rect(draw, [sx, y, sx + seg_w, y + seg_h], radius=14, fill=CARD, outline=BORDER, width=2)
    # Segments
    part_w = seg_w // len(labels)
    for i, label in enumerate(labels):
        px = sx + i * part_w
        if i == selected:
            rounded_rect(draw, [px + 4, y + 4, px + part_w - 4, y + seg_h - 4],
                         radius=12, fill=ACCENT)
            draw.text((px + part_w // 2, y + seg_h // 2), label, fill=BG, font=FONT_SM_B, anchor="mm")
        else:
            draw.text((px + part_w // 2, y + seg_h // 2), label, fill=TXT_SEC, font=FONT_SM, anchor="mm")


def draw_slider(draw, y, label, value_text=None, x_left=60, x_right=None, fill_pct=0.5, label_color=TXT_SEC, accent=ACCENT):
    """Draw a slider with label."""
    if x_right is None:
        x_right = W - 60
    # Label
    draw.text((x_left, y), label, fill=label_color, font=FONT_SM)
    if value_text:
        draw.text((x_right, y), value_text, fill=TXT_MUT, font=FONT_SM, anchor="rt")

    # Track
    ty = y + 55
    track_h = 10
    rounded_rect(draw, [x_left, ty, x_right, ty + track_h], radius=5, fill=BORDER)
    # Filled portion
    fill_x = x_left + int((x_right - x_left) * fill_pct)
    if fill_pct > 0.02:
        rounded_rect(draw, [x_left, ty, fill_x, ty + track_h], radius=5, fill=accent)
    # Thumb
    thumb_r = 18
    draw.ellipse([fill_x - thumb_r, ty + track_h // 2 - thumb_r,
                  fill_x + thumb_r, ty + track_h // 2 + thumb_r], fill=TXT_PRI, outline=accent, width=3)


def draw_action_button(draw, x, y, w, h, label, fill_color=ACCENT, text_color=BG, outline_color=None, radius=20):
    """Draw a rounded action button."""
    if outline_color:
        rounded_rect(draw, [x, y, x + w, y + h], radius=radius, fill=None, outline=outline_color, width=4)
        draw.text((x + w // 2, y + h // 2), label, fill=outline_color, font=FONT_BODY_B, anchor="mm")
    else:
        rounded_rect(draw, [x, y, x + w, y + h], radius=radius, fill=fill_color)
        draw.text((x + w // 2, y + h // 2), label, fill=text_color, font=FONT_BODY_B, anchor="mm")


def draw_small_button(draw, x, y, w, h, label, outline=True):
    """Draw a smaller outlined button."""
    if outline:
        rounded_rect(draw, [x, y, x + w, y + h], radius=14, outline=BORDER, width=3)
    else:
        rounded_rect(draw, [x, y, x + w, y + h], radius=14, fill=CARD)
    draw.text((x + w // 2, y + h // 2), label, fill=TXT_SEC, font=FONT_SM, anchor="mm")


def draw_canvas_area(draw, cx, cy, cw, ch):
    """Draw the canvas container."""
    rounded_rect(draw, [cx, cy, cx + cw, cy + ch], radius=24, fill="#F5F1ED", outline=BORDER, width=3)


def draw_3d_house(draw, cx, cy, size):
    """Draw a simple isometric 3D extruded house in clay color with shading."""
    # Isometric angles
    s = size

    # Base platform
    base_color = "#8B6F4E"
    plat_pts = [
        (cx, cy + int(s * 0.6)),
        (cx + int(s * 0.8), cy + int(s * 0.3)),
        (cx + int(s * 0.8), cy + int(s * 0.35)),
        (cx, cy + int(s * 0.65)),
        (cx - int(s * 0.8), cy + int(s * 0.35)),
        (cx - int(s * 0.8), cy + int(s * 0.3)),
    ]
    draw.polygon(plat_pts, fill=base_color)

    # ─ Main building body (isometric box) ─
    # Front face (lighter)
    body_h = int(s * 0.5)
    body_w = int(s * 0.5)
    body_d = int(s * 0.35)

    # Bottom-front-left
    bfl = (cx - int(s * 0.35), cy + int(s * 0.25))
    bfr = (cx + int(s * 0.2), cy + int(s * 0.5))
    tfl = (cx - int(s * 0.35), cy + int(s * 0.25) - body_h)
    tfr = (cx + int(s * 0.2), cy + int(s * 0.5) - body_h)

    bbl = (cx - int(s * 0.35) + int(s * 0.45), cy + int(s * 0.25) - int(s * 0.22))
    bbr = (cx + int(s * 0.2) + int(s * 0.45), cy + int(s * 0.5) - int(s * 0.22))
    tbl = (bbl[0], bbl[1] - body_h)
    tbr = (bbr[0], bbr[1] - body_h)

    # Front face
    front_face = [bfl, bfr, tfr, tfl]
    draw.polygon(front_face, fill="#D4A574")
    draw.polygon(front_face, outline="#B88A5E", width=3)

    # Right face (darker for shadow)
    right_face = [bfr, bbr, tbr, tfr]
    draw.polygon(right_face, fill="#B88A5E")
    draw.polygon(right_face, outline="#9A7350", width=3)

    # Top face (brightest)
    top_face = [tfl, tfr, tbr, tbl]
    draw.polygon(top_face, fill="#E8C49A")
    draw.polygon(top_face, outline="#D4A574", width=3)

    # ─ Roof (pyramid/prism) ─
    roof_h = int(s * 0.25)
    # Ridge line endpoints
    ridge_l = (tfl[0] + (tbl[0] - tfl[0]) // 2, tfl[1] - roof_h - (tbl[1] - tfl[1]) // 2 + 15)
    ridge_r = (tfr[0] + (tbr[0] - tfr[0]) // 2, tfr[1] - roof_h - (tbr[1] - tfr[1]) // 2 + 15)

    # Front roof face
    draw.polygon([tfl, tfr, ridge_r, ridge_l], fill="#C4956A")
    draw.polygon([tfl, tfr, ridge_r, ridge_l], outline="#A07850", width=3)

    # Right roof face
    draw.polygon([tfr, tbr, ridge_r], fill="#A07850")
    draw.polygon([tfr, tbr, ridge_r], outline="#8B6640", width=3)

    # Top roof face
    draw.polygon([tbl, tfl, ridge_l], fill="#D4A574")

    # Top ridge
    draw.polygon([tbl, tbr, ridge_r, ridge_l], fill="#DEBB8E")
    draw.polygon([tbl, tbr, ridge_r, ridge_l], outline="#C4956A", width=2)

    # ─ Door on front face ─
    door_w = int((bfr[0] - bfl[0]) * 0.22)
    door_h = int(body_h * 0.45)
    door_cx = bfl[0] + (bfr[0] - bfl[0]) // 2
    door_cy_base = bfl[1] + (bfr[1] - bfl[1]) // 2

    slope = (bfr[1] - bfl[1]) / (bfr[0] - bfl[0]) if bfr[0] != bfl[0] else 0

    d_bl = (door_cx - door_w // 2, int(door_cy_base - slope * door_w // 2))
    d_br = (door_cx + door_w // 2, int(door_cy_base + slope * door_w // 2))
    d_tl = (d_bl[0], d_bl[1] - door_h)
    d_tr = (d_br[0], d_br[1] - door_h)

    draw.polygon([d_bl, d_br, d_tr, d_tl], fill="#8B6640")
    draw.polygon([d_bl, d_br, d_tr, d_tl], outline="#6B4E30", width=2)

    # ─ Window on front face ─
    win_sz = int(door_w * 0.7)
    win_cx = bfl[0] + (bfr[0] - bfl[0]) * 3 // 4
    win_cy = bfl[1] + (bfr[1] - bfl[1]) * 3 // 4 - body_h * 2 // 3

    w_bl = (win_cx - win_sz // 2, int(win_cy + slope * (-win_sz // 2)))
    w_br = (win_cx + win_sz // 2, int(win_cy + slope * (win_sz // 2)))
    w_tl = (w_bl[0], w_bl[1] - win_sz)
    w_tr = (w_br[0], w_br[1] - win_sz)

    draw.polygon([w_bl, w_br, w_tr, w_tl], fill="#E8DDD0")
    draw.polygon([w_bl, w_br, w_tr, w_tl], outline="#8B6640", width=2)

    # ─ Chimney ─
    chim_x = tbl[0] + (tbr[0] - tbl[0]) * 3 // 4
    chim_y = tbl[1] + (tbr[1] - tbl[1]) * 3 // 4
    chim_w = 25
    chim_h = int(roof_h * 1.1)

    # Front face of chimney
    draw.rectangle([chim_x - chim_w, chim_y - chim_h, chim_x, chim_y - 5], fill="#C4956A", outline="#A07850", width=2)
    # Right face
    draw.polygon([
        (chim_x, chim_y - 5),
        (chim_x + 15, chim_y - 13),
        (chim_x + 15, chim_y - chim_h - 8),
        (chim_x, chim_y - chim_h)
    ], fill="#A07850", outline="#8B6640", width=2)
    # Top
    draw.polygon([
        (chim_x - chim_w, chim_y - chim_h),
        (chim_x, chim_y - chim_h),
        (chim_x + 15, chim_y - chim_h - 8),
        (chim_x - chim_w + 15, chim_y - chim_h - 8)
    ], fill="#DEBB8E")


def add_glow(img, x, y, w, h, color, radius=30, intensity=80):
    """Add a glow effect around a rectangular area."""
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow_draw = ImageDraw.Draw(glow)
    r, g, b = hex_to_rgb(color)
    for i in range(radius, 0, -2):
        alpha = int(intensity * (1 - i / radius) ** 2)
        glow_draw.rounded_rectangle(
            [x - i, y - i, x + w + i, y + h + i],
            radius=20 + i,
            fill=(r, g, b, alpha)
        )
    # Composite
    img_rgba = img.convert("RGBA")
    result = Image.alpha_composite(img_rgba, glow)
    return result.convert("RGB")


# ══════════════════════════════════════════════════════════════
# Screenshot 1: Draw Canvas with House
# ══════════════════════════════════════════════════════════════
def generate_01():
    img, draw = new_image()
    draw_status_bar(draw)
    draw_nav_bar(draw, "sketch2stl")
    draw_tab_bar(draw, active_index=0)

    top, bot = content_area()
    y = top + 30

    # Palette row
    draw_palette_row(draw, y, selected_index=0)
    y += 120

    # Segmented control: Brush / Eraser
    draw_segmented_control(draw, y, ["Brush", "Eraser"], selected=0)
    y += 120

    # Brush size slider
    draw_slider(draw, y, "Brush Size", "18px", fill_pct=0.57)
    y += 110

    # Canvas
    canvas_x = 60
    canvas_y = y + 10
    canvas_w = W - 120
    canvas_h = bot - canvas_y - 200
    draw_canvas_area(draw, canvas_x, canvas_y, canvas_w, canvas_h)
    draw_house_on_canvas(draw, canvas_x + 20, canvas_y + 20, canvas_w - 40, canvas_h - 40)
    y = canvas_y + canvas_h + 30

    # Action buttons row: Undo / Clear / Upload
    btn_w = (W - 120 - 60) // 3
    btn_h = 100
    btn_y = y
    draw_small_button(draw, 60, btn_y, btn_w, btn_h, "Undo")
    draw_small_button(draw, 60 + btn_w + 30, btn_y, btn_w, btn_h, "Clear")
    draw_small_button(draw, 60 + 2 * (btn_w + 30), btn_y, btn_w, btn_h, "Upload")

    img.save(os.path.join(OUT_DIR, "01_draw_canvas.png"))
    print("  01_draw_canvas.png")


# ══════════════════════════════════════════════════════════════
# Screenshot 2: Color Palette with Red Selected
# ══════════════════════════════════════════════════════════════
def generate_02():
    img, draw = new_image()
    draw_status_bar(draw)
    draw_nav_bar(draw, "sketch2stl")
    draw_tab_bar(draw, active_index=0)

    top, bot = content_area()
    y = top + 30

    # Palette row with Red selected
    draw_palette_row(draw, y, selected_index=1)
    y += 120

    # Segmented control
    draw_segmented_control(draw, y, ["Brush", "Eraser"], selected=0)
    y += 120

    # Brush size slider
    draw_slider(draw, y, "Brush Size", "16px", fill_pct=0.55)
    y += 110

    # Canvas with colorful strokes
    canvas_x = 60
    canvas_y = y + 10
    canvas_w = W - 120
    canvas_h = bot - canvas_y - 200
    draw_canvas_area(draw, canvas_x, canvas_y, canvas_w, canvas_h)
    draw_colorful_strokes(draw, canvas_x + 20, canvas_y + 20, canvas_w - 40, canvas_h - 40)
    y = canvas_y + canvas_h + 30

    # Action buttons
    btn_w = (W - 120 - 60) // 3
    btn_h = 100
    draw_small_button(draw, 60, y, btn_w, btn_h, "Undo")
    draw_small_button(draw, 60 + btn_w + 30, y, btn_w, btn_h, "Clear")
    draw_small_button(draw, 60 + 2 * (btn_w + 30), y, btn_w, btn_h, "Upload")

    img.save(os.path.join(OUT_DIR, "02_color_palette.png"))
    print("  02_color_palette.png")


# ══════════════════════════════════════════════════════════════
# Screenshot 3: Convert Settings
# ══════════════════════════════════════════════════════════════
def generate_03():
    img, draw = new_image()
    draw_status_bar(draw)
    draw_nav_bar(draw, "Convert")
    draw_tab_bar(draw, active_index=1)

    top, bot = content_area()
    y = top + 40

    # Section: EXTRUSION HEIGHTS
    draw.text((60, y), "EXTRUSION HEIGHTS", fill=TXT_MUT, font=FONT_SECTION)
    y += 60

    # Card background for extrusion heights
    card_y = y
    extrusion_colors = [
        (PAL_BLACK, "Black", "5.0mm", 0.5),
        (PAL_RED, "Red", "8.0mm", 0.8),
        (PAL_BLUE, "Blue", "6.0mm", 0.6),
        (PAL_GREEN, "Green", "4.0mm", 0.4),
        (PAL_ORANGE, "Orange", "3.0mm", 0.3),
    ]
    row_h = 100
    card_h = len(extrusion_colors) * row_h + 40
    rounded_rect(draw, [40, card_y, W - 40, card_y + card_h], radius=20, fill=CARD, outline=BORDER, width=2)

    slider_y = card_y + 30
    for color, name, val, pct in extrusion_colors:
        # Color dot (larger)
        dot_sz = 36
        draw.ellipse([80, slider_y + 4, 80 + dot_sz, slider_y + 4 + dot_sz], fill=color,
                     outline=BORDER if color == PAL_BLACK else None, width=2)
        # Label
        draw.text((130, slider_y + 4), name, fill=TXT_PRI, font=FONT_BODY_B)
        # Value
        draw.text((W - 80, slider_y + 4), val, fill=TXT_MUT, font=FONT_SM, anchor="rt")
        # Track
        track_y = slider_y + 58
        track_left = 80
        track_right = W - 80
        rounded_rect(draw, [track_left, track_y, track_right, track_y + 10], radius=5, fill=BORDER)
        fill_x = track_left + int((track_right - track_left) * pct)
        rounded_rect(draw, [track_left, track_y, fill_x, track_y + 10], radius=5, fill=color if color != PAL_BLACK else ACCENT)
        # Thumb
        draw.ellipse([fill_x - 16, track_y + 5 - 16, fill_x + 16, track_y + 5 + 16],
                     fill=TXT_PRI, outline=color if color != PAL_BLACK else ACCENT, width=3)
        slider_y += row_h

    y = card_y + card_h + 40

    # Section: PARAMETERS
    draw.text((60, y), "PARAMETERS", fill=TXT_MUT, font=FONT_SECTION)
    y += 60

    # Card for parameters
    param_card_y = y
    params = [
        ("Base Thickness", "2.0mm", 0.4),
        ("Scale", "1.0x", 0.33),
        ("Upsample", "2x", 0.5),
        ("Blur Radius", "1.5px", 0.3),
        ("Min Area", "50px", 0.25),
        ("Base Margin", "10px", 0.2),
    ]
    param_card_h = len(params) * 88 + 30
    rounded_rect(draw, [40, param_card_y, W - 40, param_card_y + param_card_h], radius=20, fill=CARD, outline=BORDER, width=2)

    py = param_card_y + 20
    for name, val, pct in params:
        draw.text((80, py + 2), name, fill=TXT_PRI, font=FONT_SM)
        draw.text((W - 80, py + 2), val, fill=TXT_MUT, font=FONT_SM, anchor="rt")
        track_y = py + 48
        track_left = 80
        track_right = W - 80
        rounded_rect(draw, [track_left, track_y, track_right, track_y + 8], radius=4, fill=BORDER)
        fill_x = track_left + int((track_right - track_left) * pct)
        rounded_rect(draw, [track_left, track_y, fill_x, track_y + 8], radius=4, fill=ACCENT)
        draw.ellipse([fill_x - 14, track_y + 4 - 14, fill_x + 14, track_y + 4 + 14],
                     fill=TXT_PRI, outline=ACCENT, width=3)
        py += 88

    y = param_card_y + param_card_h + 40

    # Convert to STL button
    btn_w = W - 120
    btn_h = 120
    btn_x = 60
    draw_action_button(draw, btn_x, y, btn_w, btn_h, "Convert to STL", fill_color=ACCENT, text_color=BG, radius=24)

    img.save(os.path.join(OUT_DIR, "03_settings.png"))
    print("  03_settings.png")


# ══════════════════════════════════════════════════════════════
# Screenshot 4: 3D Preview
# ══════════════════════════════════════════════════════════════
def generate_04():
    img, draw = new_image()
    draw_status_bar(draw)
    draw_nav_bar(draw, "3D Preview")
    draw_tab_bar(draw, active_index=2)

    top, bot = content_area()

    # 3D preview area
    preview_y = top + 20
    preview_h = bot - top - 280

    # Subtle grid floor
    grid_y_center = top + preview_h // 2 + 200
    for i in range(-10, 11):
        alpha_line = max(0, 255 - abs(i) * 20)
        line_color = f"#{max(0x1A + 8, min(0xFF, 0x1A + abs(30 - abs(i) * 2))):02x}" \
                     f"{max(0x14 + 6, min(0xFF, 0x14 + abs(24 - abs(i) * 2))):02x}" \
                     f"{max(0x10 + 5, min(0xFF, 0x10 + abs(20 - abs(i) * 2))):02x}"
        gx = W // 2 + i * 60
        # Horizontal-ish
        draw.line([max(0, gx - 400), grid_y_center - 80, min(W, gx + 400), grid_y_center + 80],
                  fill="#252018", width=1)
        gy = grid_y_center + i * 20
        draw.line([100, gy, W - 100, gy], fill="#252018", width=1)

    # Draw 3D house
    draw_3d_house(draw, W // 2, top + preview_h // 2 - 30, 380)

    # "Ready" chip top-right
    chip_x = W - 240
    chip_y = top + 30
    chip_w = 170
    chip_h = 64
    rounded_rect(draw, [chip_x, chip_y, chip_x + chip_w, chip_y + chip_h], radius=chip_h // 2,
                 fill="#1B3D1B", outline="#34C759", width=3)
    # Green dot
    draw.ellipse([chip_x + 18, chip_y + chip_h // 2 - 8, chip_x + 34, chip_y + chip_h // 2 + 8], fill="#34C759")
    draw.text((chip_x + chip_w // 2 + 10, chip_y + chip_h // 2), "Ready", fill="#34C759", font=FONT_SM_B, anchor="mm")

    # Bottom buttons
    btn_y = bot - 200
    btn_h = 110
    gap = 30
    btn_w1 = (W - 120 - gap) * 6 // 10
    btn_w2 = (W - 120 - gap) * 4 // 10

    # Download STL button
    draw_action_button(draw, 60, btn_y, btn_w1, btn_h, "Download STL", fill_color=ACCENT, text_color=BG, radius=24)
    # Edit Drawing button (outline)
    draw_action_button(draw, 60 + btn_w1 + gap, btn_y, btn_w2, btn_h, "Edit Drawing",
                       outline_color=ACCENT, radius=24)

    img.save(os.path.join(OUT_DIR, "04_3d_preview.png"))
    print("  04_3d_preview.png")


# ══════════════════════════════════════════════════════════════
# Screenshot 5: Upload with Glow
# ══════════════════════════════════════════════════════════════
def generate_05():
    img, draw = new_image()
    draw_status_bar(draw)
    draw_nav_bar(draw, "sketch2stl")
    draw_tab_bar(draw, active_index=0)

    top, bot = content_area()
    y = top + 30

    # Palette row
    draw_palette_row(draw, y, selected_index=0)
    y += 120

    # Segmented control
    draw_segmented_control(draw, y, ["Brush", "Eraser"], selected=0)
    y += 120

    # Brush size slider
    draw_slider(draw, y, "Brush Size", "12px", fill_pct=0.4)
    y += 110

    # Canvas with cat
    canvas_x = 60
    canvas_y = y + 10
    canvas_w = W - 120
    canvas_h = bot - canvas_y - 200
    draw_canvas_area(draw, canvas_x, canvas_y, canvas_w, canvas_h)

    # "Uploaded" overlay feel — slightly tinted canvas
    rounded_rect(draw, [canvas_x + 4, canvas_y + 4, canvas_x + canvas_w - 4, canvas_y + canvas_h - 4],
                 radius=22, fill="#EDE8E2")

    draw_cat_silhouette(draw, canvas_x + 20, canvas_y + 20, canvas_w - 40, canvas_h - 40)

    # "Uploaded Image" label on canvas
    label_y = canvas_y + canvas_h - 70
    rounded_rect(draw, [canvas_x + canvas_w // 2 - 150, label_y, canvas_x + canvas_w // 2 + 150, label_y + 50],
                 radius=12, fill="#2A2118")
    draw.text((canvas_x + canvas_w // 2, label_y + 25), "Uploaded Image", fill=ACCENT, font=FONT_SM_B, anchor="mm")

    y = canvas_y + canvas_h + 30

    # Action buttons row
    btn_w = (W - 120 - 60) // 3
    btn_h = 100
    draw_small_button(draw, 60, y, btn_w, btn_h, "Undo")
    draw_small_button(draw, 60 + btn_w + 30, y, btn_w, btn_h, "Clear")

    # Upload button (will get glow)
    upload_x = 60 + 2 * (btn_w + 30)
    upload_y = y
    # Draw it as filled to stand out
    rounded_rect(draw, [upload_x, upload_y, upload_x + btn_w, upload_y + btn_h],
                 radius=14, fill=ACCENT)
    draw.text((upload_x + btn_w // 2, upload_y + btn_h // 2), "Upload", fill=BG, font=FONT_SM_B, anchor="mm")

    # Add glow effect
    img = add_glow(img, upload_x, upload_y, btn_w, btn_h, ACCENT, radius=45, intensity=100)

    img.save(os.path.join(OUT_DIR, "05_upload.png"))
    print("  05_upload.png")


# ══════════════════════════════════════════════════════════════
# Main
# ══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    print("Generating App Store screenshots …")
    generate_01()
    generate_02()
    generate_03()
    generate_04()
    generate_05()
    print(f"\nAll 5 screenshots saved to {OUT_DIR}/")

    # Verify sizes
    for fname in sorted(os.listdir(OUT_DIR)):
        if fname.endswith(".png"):
            im = Image.open(os.path.join(OUT_DIR, fname))
            print(f"  {fname}: {im.size[0]}x{im.size[1]}")
