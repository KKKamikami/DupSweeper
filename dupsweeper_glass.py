#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cross-platform macOS 27-inspired Liquid Glass + soft macaron styling for Tk.

Uses 4x supersampled Pillow 9-slice image elements so rounded frosted glass
cards, specular highlights, and capsule buttons look refined on Windows,
macOS, and Ubuntu while preserving native ttk widgets and accessibility.
"""
from __future__ import annotations

import sys

MACARON_GLASS = {
    'bg': '#F4F1F3',
    'surface': '#FCFBF9',
    'surface_pure': '#FFFFFF',
    'oat': '#F5F2EE',
    'header_bg': '#EFEBE6',
    'text': '#332D2A',
    'muted': '#746B65',
    'line': '#E2DBD4',
    'accent': '#689C83',
    'warn': '#7A531E',
    'red': '#7C3226',
    # Low-saturation macaron accents (fill, active, pressed, border, text)
    'sage': '#D7EBE0',
    'sage_active': '#C6E2D2',
    'sage_pressed': '#B9D8C6',
    'sage_border': '#BBD8C8',
    'sage_text': '#1F4A33',
    'blue': '#DDE7F4',
    'blue_active': '#CBDCEF',
    'blue_pressed': '#BDD1E8',
    'blue_border': '#C2D3E7',
    'blue_text': '#263F61',
    'lavender': '#E7DFF3',
    'lavender_active': '#D9CDE9',
    'lavender_pressed': '#CDC0E1',
    'lavender_border': '#CFC1E3',
    'lavender_text': '#3F2B5B',
    'peach': '#F6DCD6',
    'peach_active': '#EFC9C0',
    'peach_pressed': '#E6BBB1',
    'peach_border': '#E4BFB6',
    'peach_text': '#722F24',
    'cream': '#FAF1DF',
    'tab_idle': '#F2EFEA',
    'tab_idle_active': '#ECE7F4',
    'tab_idle_border': '#E1DCD5',
    'disabled_bg': '#F1EFEC',
    'disabled_border': '#E4E0DB',
    'disabled_fg': '#A69E96',
}


def _hex_rgba(hx: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = hx.lstrip('#')
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha


def apply_window_glass(root) -> None:
    """Apply subtle native rounded corners / soft tint on Windows 11/10."""
    if sys.platform != 'win32':
        return
    try:
        import ctypes
        root.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(root.winfo_id())
        if not hwnd:
            hwnd = root.winfo_id()
        # DWMWA_WINDOW_CORNER_PREFERENCE (33) -> DWMWCP_ROUND (2)
        pref = ctypes.c_int(2)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, 33, ctypes.byref(pref), ctypes.sizeof(pref)
        )
        # DWMWA_CAPTION_COLOR (35) -> soft pearl #F4F1F3 (BGR: 0x00F3F1F4)
        caption = ctypes.c_int(0x00F3F1F4)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, 35, ctypes.byref(caption), ctypes.sizeof(caption)
        )
        # DWMWA_TEXT_COLOR (36) -> cocoa charcoal #332D2A (BGR: 0x002A2D33)
        text_col = ctypes.c_int(0x002A2D33)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, 36, ctypes.byref(text_col), ctypes.sizeof(text_col)
        )
    except Exception:
        pass


def _make_pill_image(fill: str, border: str, radius: int, master, top_glow: int = 120):
    """Create a 4x supersampled Liquid Glass rounded button 9-slice image."""
    from PIL import Image, ImageDraw, ImageTk

    w, h = 64, 34
    s = 4
    im = Image.new('RGBA', (w * s, h * s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    pad = 2 * s
    r = radius * s
    # Soft subtle bottom contact shadow
    draw.rounded_rectangle(
        (pad, pad + 2 * s, w * s - pad, h * s - s),
        radius=r,
        fill=(60, 48, 44, 18),
    )
    # Main frosted fill
    draw.rounded_rectangle(
        (pad, pad, w * s - pad, h * s - pad - s),
        radius=r,
        fill=_hex_rgba(fill, 255),
        outline=_hex_rgba(border, 255),
        width=max(2, s),
    )
    # Liquid Glass specular top-edge highlight
    if top_glow > 0:
        inner = pad + s
        draw.rounded_rectangle(
            (inner, inner, w * s - inner, h * s - inner - s),
            radius=max(2, r - s),
            outline=(255, 255, 255, top_glow),
            width=max(2, s),
        )
        # Soft luminous sheen on upper half
        sheen = Image.new('RGBA', (w * s, h * s), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sheen)
        sd.rounded_rectangle(
            (inner + s, inner + s, w * s - inner - s, h * s // 2),
            radius=max(2, r - 2 * s),
            fill=(255, 255, 255, max(12, top_glow // 4)),
        )
        im = Image.alpha_composite(im, sheen)
    out = im.resize((w, h), Image.Resampling.LANCZOS)
    return ImageTk.PhotoImage(out, master=master)


def _make_glass_card(fill: str, border: str, master):
    """Create a 9-slice frosted glass card with crisp specular rim & shadow."""
    from PIL import Image, ImageDraw, ImageTk

    w, h = 84, 84
    s = 4
    im = Image.new('RGBA', (w * s, h * s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    pad = 4 * s
    r = 14 * s
    # Diffused soft drop shadow
    draw.rounded_rectangle(
        (pad - s, pad + 2 * s, w * s - pad + s, h * s - pad + 4 * s),
        radius=r + s,
        fill=(70, 58, 54, 14),
    )
    draw.rounded_rectangle(
        (pad, pad + s, w * s - pad, h * s - pad + 2 * s),
        radius=r,
        fill=(70, 58, 54, 16),
    )
    # Frosted glass body
    draw.rounded_rectangle(
        (pad, pad, w * s - pad, h * s - pad),
        radius=r,
        fill=_hex_rgba(fill, 250),
        outline=_hex_rgba(border, 255),
        width=s,
    )
    # Bright inner rim highlight (Liquid Glass bevel)
    draw.rounded_rectangle(
        (pad + s, pad + s, w * s - pad - s, h * s - pad - s),
        radius=r - s,
        outline=(255, 255, 255, 225),
        width=s,
    )
    out = im.resize((w, h), Image.Resampling.LANCZOS)
    return ImageTk.PhotoImage(out, master=master)


def make_aurora_backdrop(width: int, height: int, master):
    """Generate a dreamy low-saturation macaron frosted aurora backdrop."""
    from PIL import Image, ImageDraw, ImageFilter, ImageTk

    w = max(320, min(width, 2560))
    h = max(240, min(height, 1600))
    # Render at quarter resolution then blur & upscale for silky smoothness & speed
    sw, sh = max(80, w // 4), max(60, h // 4)
    im = Image.new('RGB', (sw, sh), '#F5F2F0')
    draw = ImageDraw.Draw(im)
    blobs = [
        # Soft sakura pink glow (top-left)
        ((-sw * 0.15, -sh * 0.25, sw * 0.65, sh * 0.65), '#F3DDE2'),
        # Soft lavender mist (top-right)
        ((sw * 0.50, -sh * 0.20, sw * 1.20, sh * 0.65), '#E6E0F4'),
        # Soft sage mint breeze (bottom-left)
        ((-sw * 0.10, sh * 0.48, sw * 0.62, sh * 1.25), '#DCEEE3'),
        # Soft sky blue frost (bottom-right)
        ((sw * 0.48, sh * 0.45, sw * 1.20, sh * 1.25), '#DDE9F5'),
        # Warm cream pearl center highlight
        ((sw * 0.22, sh * 0.18, sw * 0.80, sh * 0.82), '#FAF7F3'),
    ]
    for box, color in blobs:
        draw.ellipse(box, fill=color)
    im = im.filter(ImageFilter.GaussianBlur(radius=max(10, min(sw, sh) // 6)))
    im = im.resize((w, h), Image.Resampling.BICUBIC)
    return ImageTk.PhotoImage(im, master=master)


def install_glass_styles(style, root, base_font: str) -> list:
    """Register Liquid Glass 9-slice button, card, and badge ttk styles.

    Returns a list of PhotoImage references that the caller must keep alive.
    """
    c = MACARON_GLASS
    refs: list = []

    def reg_btn(style_name: str, elem_name: str, normal, active, pressed, disabled,
                fg: str, font_spec, pad=(12, 6), radius: int = 11):
        img_n = _make_pill_image(normal[0], normal[1], radius, root, top_glow=145)
        img_a = _make_pill_image(active[0], active[1], radius, root, top_glow=180)
        img_p = _make_pill_image(pressed[0], pressed[1], radius, root, top_glow=90)
        img_d = _make_pill_image(disabled[0], disabled[1], radius, root, top_glow=60)
        refs.extend([img_n, img_a, img_p, img_d])
        style.element_create(
            elem_name, 'image', img_n,
            ('pressed', img_p), ('active', img_a), ('disabled', img_d),
            border=(14, 10, 14, 10), sticky='nsew',
        )
        style.layout(style_name, [
            (elem_name, {'sticky': 'nsew', 'children': [
                ('Button.padding', {'sticky': 'nsew', 'children': [
                    ('Button.label', {'sticky': 'nsew'}),
                ]}),
            ]}),
        ])
        style.configure(style_name, padding=pad, foreground=fg, font=font_spec,
                        background=c['bg'], anchor='center')
        style.map(style_name, foreground=[('disabled', c['disabled_fg'])])

    reg_btn('TButton', 'GlassBtn.secondary',
            (c['blue'], c['blue_border']),
            (c['blue_active'], c['blue_border']),
            (c['blue_pressed'], c['blue_border']),
            (c['disabled_bg'], c['disabled_border']),
            c['blue_text'], (base_font, 10))
    reg_btn('Primary.TButton', 'GlassBtn.primary',
            (c['sage'], c['sage_border']),
            (c['sage_active'], c['sage_border']),
            (c['sage_pressed'], c['sage_border']),
            (c['disabled_bg'], c['disabled_border']),
            c['sage_text'], (base_font, 10, 'bold'))
    reg_btn('Danger.TButton', 'GlassBtn.danger',
            (c['peach'], c['peach_border']),
            (c['peach_active'], c['peach_border']),
            (c['peach_pressed'], c['peach_border']),
            (c['disabled_bg'], c['disabled_border']),
            c['peach_text'], (base_font, 10, 'bold'))
    reg_btn('Tabs.TButton', 'GlassBtn.tab_idle',
            (c['tab_idle'], c['tab_idle_border']),
            (c['tab_idle_active'], c['lavender_border']),
            (c['lavender'], c['lavender_border']),
            (c['disabled_bg'], c['disabled_border']),
            c['muted'], (base_font, 10), pad=(8, 6), radius=10)
    reg_btn('SelectedTabs.TButton', 'GlassBtn.tab_sel',
            (c['lavender'], c['lavender_border']),
            (c['lavender_active'], c['lavender_border']),
            (c['lavender_pressed'], c['lavender_border']),
            (c['disabled_bg'], c['disabled_border']),
            c['lavender_text'], (base_font, 10, 'bold'), pad=(8, 6), radius=10)

    # Frosted rounded glass card element
    card_img = _make_glass_card(c['surface'], c['line'], root)
    refs.append(card_img)
    style.element_create('GlassCard.border', 'image', card_img, border=(20, 20, 20, 20), sticky='nsew')
    style.layout('Panel.TFrame', [
        ('GlassCard.border', {'sticky': 'nsew', 'children': [
            ('Frame.padding', {'sticky': 'nsew'}),
        ]}),
    ])
    style.configure('Panel.TFrame', background=c['surface'])

    # Menubutton pill (uses lavender glass)
    mb_n = _make_pill_image(c['lavender'], c['lavender_border'], 11, root, top_glow=150)
    mb_a = _make_pill_image(c['lavender_active'], c['lavender_border'], 11, root, top_glow=180)
    mb_d = _make_pill_image(c['disabled_bg'], c['disabled_border'], 11, root, top_glow=60)
    refs.extend([mb_n, mb_a, mb_d])
    style.element_create('GlassBtn.menu', 'image', mb_n,
                         ('active', mb_a), ('disabled', mb_d),
                         border=(14, 10, 14, 10), sticky='nsew')
    style.layout('TMenubutton', [
        ('GlassBtn.menu', {'sticky': 'nsew', 'children': [
            ('Menubutton.indicator', {'side': 'right', 'sticky': ''}),
            ('Menubutton.padding', {'sticky': 'nsew', 'children': [
                ('Menubutton.label', {'sticky': 'nsew'}),
            ]}),
        ]}),
    ])
    style.configure('TMenubutton', padding=(12, 6), foreground=c['lavender_text'],
                    background=c['bg'], font=(base_font, 10))
    style.map('TMenubutton', foreground=[('disabled', c['disabled_fg'])])

    # Pill version badge
    badge_img = _make_pill_image(c['lavender'], c['lavender_border'], 12, root, top_glow=160)
    refs.append(badge_img)
    style.element_create('GlassBadge.bg', 'image', badge_img, border=(14, 10, 14, 10), sticky='nsew')
    style.layout('Badge.TLabel', [
        ('GlassBadge.bg', {'sticky': 'nsew', 'children': [
            ('Label.padding', {'sticky': 'nsew', 'children': [
                ('Label.label', {'sticky': 'nsew'}),
            ]}),
        ]}),
    ])
    style.configure('Badge.TLabel', padding=(12, 5), foreground=c['lavender_text'],
                    background=c['bg'], font=(base_font, 9, 'bold'))

    return refs
