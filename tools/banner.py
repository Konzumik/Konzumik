"""Обложка профиля в стиле обложек проектов: тёмный градиент, сетка, ник, четыре проекта миниатюрами.
Использование: python3 tools/banner.py docs/banner.png обложка1.png обложка2.png …"""
import sys

import cairo
import gi

gi.require_version("Pango", "1.0")
gi.require_version("PangoCairo", "1.0")
from gi.repository import Pango, PangoCairo  # noqa: E402

W, H = 1600, 520
YELLOW, CYAN, GREY = (1, 0.83, 0), (0.31, 0.85, 1), (0.6, 0.62, 0.7)


def text(cr, x, y, markup, size, rgb=(0.92, 0.94, 0.97), font="JetBrains Mono"):
    lay = PangoCairo.create_layout(cr)
    lay.set_font_description(Pango.FontDescription.from_string(f"{font} {size}px"))
    lay.set_markup(markup, -1)
    cr.move_to(x, y)
    cr.set_source_rgb(*rgb)
    PangoCairo.show_layout(cr, lay)
    return lay.get_pixel_size()


def rounded(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -1.5708, 0)
    cr.arc(x + w - r, y + h - r, r, 0, 1.5708)
    cr.arc(x + r, y + h - r, r, 1.5708, 3.1416)
    cr.arc(x + r, y + r, r, 3.1416, 4.7124)
    cr.close_path()


def main(out, *thumbs):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(s)
    bg = cairo.LinearGradient(0, 0, W, H)
    bg.add_color_stop_rgb(0, 0.03, 0.03, 0.055)
    bg.add_color_stop_rgb(1, 0.06, 0.035, 0.08)
    cr.set_source(bg)
    cr.paint()
    cr.set_source_rgba(*CYAN, 0.035)
    for i in range(0, W, 40):
        cr.rectangle(i, 0, 1, H)
    for i in range(0, H, 40):
        cr.rectangle(0, i, W, 1)
    cr.fill()

    text(cr, 95, 60, "<b>kon<span color='#ffd400'>zumik</span></b>", 84, font="JetBrains Mono ExtraBold")
    text(cr, 101, 172, "tools for my Linux desktop and the games I play", 22, CYAN)
    text(cr, 101, 208, "Rust · Go · Python  —  Fedora + Hyprland", 18, GREY)

    # миниатюры обложек проектов — веером справа налево, с неоновой рамкой
    tw, th = 336, 160
    gap = 30
    x0, y0 = (W - len(thumbs) * tw - (len(thumbs) - 1) * gap) / 2, 290
    for i, path in enumerate(thumbs):
        img = cairo.ImageSurface.create_from_png(path)
        x = x0 + i * (tw + gap)
        y = y0 + (12 if i % 2 else 0)
        glow = cairo.RadialGradient(x + tw / 2, y + th / 2, th / 2, x + tw / 2, y + th / 2, tw / 1.4)
        glow.add_color_stop_rgba(0, *CYAN, 0.12)
        glow.add_color_stop_rgba(1, *CYAN, 0)
        cr.set_source(glow)
        cr.paint()  # градиент сам гаснет к краю — без квадратных границ
        cr.save()
        rounded(cr, x, y, tw, th, 8)
        cr.clip()
        k = tw / img.get_width()
        cr.scale(k, k)
        cr.set_source_surface(img, x / k, y / k + (th / k - img.get_height()) / 2)
        cr.get_source().set_filter(cairo.FILTER_GOOD)
        cr.paint()
        cr.restore()
        rounded(cr, x, y, tw, th, 8)
        cr.set_source_rgba(*(YELLOW if i == 0 else CYAN), 0.7)
        cr.set_line_width(1.5)
        cr.stroke()
    s.write_to_png(out)
    print("готово:", out)


if __name__ == "__main__":
    main(*sys.argv[1:])
