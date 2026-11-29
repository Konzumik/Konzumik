"""Обложки README всех проектов и визитки — в стиле темы cyberpunk konzumik (как его новая вкладка
Firefox и hyprlock): фон 0a0d10, сетка 48px еле видная, снизу красноватый тон, затемнение по краям,
тонкие красные HUD-уголки со срезом и рисками, один жёлтый квадратик, шрифт Tektur, срезанные углы,
красный интерфейс, циан — выделение, жёлтый — редко. Без свечения.

    LD_PRELOAD=…/libgtk4-layer-shell.so.0 python3 tools/covers.py <папка-с-материалами> <папка-вывода>

Материалы: coda_sheet.png (лист кадров examples/snapshot coda), speedo.png (кадр демо speedo),
soundpad.png (скриншот окна soundpad). Радар dotahelper рисуется его же кодом."""
import math
import pathlib
import sys

import cairo
import gi

gi.require_version("Pango", "1.0")
gi.require_version("PangoCairo", "1.0")
from gi.repository import Pango, PangoCairo  # noqa: E402

BG = (0x0a / 255, 0x0d / 255, 0x10 / 255)
SURF = (0x11 / 255, 0x16 / 255, 0x1b / 255)
RED = (1, 0x3b / 255, 0x4e / 255)
RED_DIM = (0x5a / 255, 0x16 / 255, 0x20 / 255)
CYAN = (0x5e / 255, 0xf6 / 255, 1)
YELLOW = (0xfc / 255, 0xee / 255, 0x0a / 255)
TEXT = (0xd7 / 255, 0xe6 / 255, 0xe8 / 255)
MUTED = (0x5d / 255, 0x6b / 255, 0x70 / 255)
HOME = pathlib.Path.home()


def hexc(rgb):
    return "#%02x%02x%02x" % tuple(round(v * 255) for v in rgb)


def text(cr, x, y, markup, size, rgb=TEXT, font="Tektur", spacing=0, weight=""):
    lay = PangoCairo.create_layout(cr)
    lay.set_font_description(Pango.FontDescription.from_string(f"{font} {weight} {size}px"))
    if spacing:
        markup = f"<span letter_spacing='{int(spacing * 1024)}'>{markup}</span>"
    lay.set_markup(markup, -1)
    cr.move_to(x, y)
    cr.set_source_rgb(*rgb)
    PangoCairo.show_layout(cr, lay)
    return lay.get_pixel_size()


def chamfer(cr, x, y, w, h, c):
    """Прямоугольник со срезанными правым верхним и левым нижним углами."""
    cr.new_path()
    cr.move_to(x, y)
    cr.line_to(x + w - c, y)
    cr.line_to(x + w, y + c)
    cr.line_to(x + w, y + h)
    cr.line_to(x + c, y + h)
    cr.line_to(x, y + h - c)
    cr.close_path()


def background(cr, w, h):
    cr.set_source_rgb(*BG)
    cr.paint()
    cr.set_source_rgba(*TEXT, 0.035)  # сетка 48px
    for i in range(0, w, 48):
        cr.rectangle(i, 0, 1, h)
    for i in range(0, h, 48):
        cr.rectangle(0, i, w, 1)
    cr.fill()
    g = cairo.LinearGradient(0, h * 0.45, 0, h)  # снизу красноватый тон
    g.add_color_stop_rgba(0, *RED, 0)
    g.add_color_stop_rgba(1, *RED, 0.09)
    cr.set_source(g)
    cr.paint()
    v = cairo.RadialGradient(w / 2, h / 2, min(w, h) * 0.35, w / 2, h / 2, max(w, h) * 0.75)  # затемнение по краям
    v.add_color_stop_rgba(0, 0, 0, 0, 0)
    v.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    cr.set_source(v)
    cr.paint()


def hud_corners(cr, w, h, off=20, size=120, cut=14):
    """Тонкие красные уголки со срезом и рисками в углах кадра; жёлтый квадратик — только слева сверху."""
    cr.set_line_width(1.5)
    cr.set_source_rgb(*RED)
    for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        ox = off if sx > 0 else w - off
        oy = off if sy > 0 else h - off
        cr.new_path()
        cr.move_to(ox + sx * size, oy)
        cr.line_to(ox + sx * cut, oy)
        cr.line_to(ox, oy + sy * cut)
        cr.line_to(ox, oy + sy * size)
        cr.stroke()
        for k in (1, 2, 3):  # риски
            cr.move_to(ox + sx * (cut + 14 * k + 16), oy + sy * 4)
            cr.line_to(ox + sx * (cut + 14 * k + 16), oy + sy * 9)
            cr.move_to(ox + sx * 4, oy + sy * (cut + 14 * k + 16))
            cr.line_to(ox + sx * 9, oy + sy * (cut + 14 * k + 16))
        cr.stroke()
    cr.set_source_rgb(*YELLOW)
    cr.rectangle(off + 8, off + 8, 7, 7)
    cr.fill()


def frame(cr, x, y, w, h, label, cut=18):
    """Рамка под картинку проекта: подложка, тонкая линия, красный отрезок у среза, ярлык сверху."""
    chamfer(cr, x, y, w, h, cut)
    cr.set_source_rgba(*SURF, 0.85)
    cr.fill_preserve()
    cr.set_source_rgb(*RED_DIM)
    cr.set_line_width(1)
    cr.stroke()
    cr.set_source_rgb(*RED)
    cr.set_line_width(2)
    cr.move_to(x + w - cut - 70, y)
    cr.line_to(x + w - cut, y)
    cr.line_to(x + w, y + cut)
    cr.line_to(x + w, y + cut + 70)
    cr.stroke()
    cr.rectangle(x, y - 26, 8, 8)
    cr.set_source_rgb(*RED)
    cr.fill()
    text(cr, x + 16, y - 33, label, 13, RED, spacing=2.5, weight="SemiBold")


def place(cr, img, x, y, w, h, pad=14):
    """Вписать картинку в рамку с отступом, по центру, без искажений."""
    iw, ih = img.get_width(), img.get_height()
    k = min((w - 2 * pad) / iw, (h - 2 * pad) / ih)
    cr.save()
    cr.translate(x + (w - iw * k) / 2, y + (h - ih * k) / 2)
    cr.scale(k, k)
    cr.set_source_surface(img, 0, 0)
    cr.get_source().set_filter(cairo.FILTER_GOOD)
    cr.paint()
    cr.restore()


def cover(out, num, title, accent, tagline, features, stack, visual, vlabel):
    W, H = 1600, 760
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(s)
    background(cr, W, H)
    hud_corners(cr, W, H)
    text(cr, 160, 26, f"KONZUMIK  //  PROJECT {num:02d}", 13, MUTED, spacing=3, weight="Medium")
    tw, _ = text(cr, W - 330, 26, "STATUS", 13, MUTED, spacing=3, weight="Medium")
    cr.arc(W - 330 + tw + 18, 35, 4, 0, 2 * math.pi)
    cr.set_source_rgb(*CYAN)
    cr.fill()
    text(cr, W - 330 + tw + 30, 26, "ONLINE", 13, CYAN, spacing=3, weight="Medium")

    vx, vy, vw, vh = 60, 110, 860, 580
    frame(cr, vx, vy, vw, vh, vlabel)
    visual(cr, vx, vy, vw, vh)

    x = 980
    tw, th = text(cr, x, 120, f"{title}<span color='{hexc(RED)}'>{accent}</span>", 74, TEXT, weight="Black")
    cr.set_source_rgb(*RED)
    cr.rectangle(x + 2, 120 + th + 6, 300, 1.5)
    cr.fill()
    cr.set_source_rgb(*CYAN)
    cr.rectangle(x + 306, 120 + th + 6, 40, 1.5)
    cr.fill()
    y = 120 + th + 28
    _, h1 = text(cr, x + 2, y, tagline, 21, TEXT, weight="Medium")
    y += h1 + 30
    for i, f in enumerate(features, 1):
        text(cr, x + 2, y, f"{i:02d}", 15, RED, spacing=1, weight="SemiBold")
        _, fh = text(cr, x + 44, y - 1, f, 17, TEXT)
        y += max(fh, 22) + 14
    text(cr, x + 2, H - 110, stack, 14, MUTED, spacing=2.5, weight="Medium")
    cr.rectangle(x + 2, H - 70, 8, 8)
    cr.set_source_rgb(*RED)
    cr.fill()
    text(cr, x + 18, H - 76, "BUILT WITH CLAUDE CODE", 13, MUTED, spacing=3, weight="Medium")
    s.write_to_png(str(out))
    return s


def img_visual(path, pad=18):
    def draw(cr, x, y, w, h):
        place(cr, cairo.ImageSurface.create_from_png(str(path)), x, y, w, h, pad)
    return draw


def coda_visual(sheet):
    """Лист examples/snapshot: 2×2 панели 990×513 с отступами — раскладываем с подписями режимов."""
    src = cairo.ImageSurface.create_from_png(str(sheet))
    panels = [(10, 10), (1010, 10), (10, 543), (1010, 543)]
    names = ["01 BARS", "02 MIRROR", "03 MOUNTAINS", "04 RING"]

    def draw(cr, x, y, w, h):
        pw, ph = (w - 3 * 22) / 2, (h - 3 * 22 - 2 * 20) / 2
        for i, (sx, sy) in enumerate(panels):
            cx = x + 22 + (i % 2) * (pw + 22)
            cy = y + 22 + (i // 2) * (ph + 42)
            k = min(pw / 990, ph / 513)
            cr.save()
            cr.rectangle(cx, cy, 990 * k, 513 * k)
            cr.clip()
            cr.translate(cx - sx * k, cy - sy * k)
            cr.scale(k, k)
            cr.set_source_surface(src, 0, 0)
            cr.get_source().set_filter(cairo.FILTER_GOOD)
            cr.paint()
            cr.restore()
            cr.rectangle(cx, cy, 990 * k, 513 * k)
            cr.set_source_rgb(*RED_DIM)
            cr.set_line_width(1)
            cr.stroke()
            text(cr, cx, cy + 513 * k + 6, names[i], 12, MUTED, spacing=2.5, weight="Medium")
    return draw


def dotahelper_visual():
    """Радар и панель подсказок — тем же кодом, что в игре (tools/preview.py dotahelper)."""
    root = HOME / "Документы" / "dotahelper"
    sys.path.insert(0, str(root / "tools"))
    sys.path.insert(0, str(root))
    import preview as pv  # noqa: E402
    lines = [
        pv.scenario(285, (-1100, -3550), {"good_9": 3}),
        pv.scenario(313, (1450, -4250), {"good_4": 5, "good_9": 5}),
        pv.scenario(330, (2300, -3300), {"good_4": 5, "good_9": 5, "good_15": 5}, idle=26).split("\n")[0],
    ]
    pv.PANEL = "\n".join(lines)
    pv.clock[0] = 413
    pv.dh.state["match"] = pv._M()

    def draw(cr, x, y, w, h):
        size = 440
        pv.dh.args.radar = 2600
        pv.draw_radar(cr, x + 26, y + (h - size) / 2, size)
        cr.save()
        cr.translate(x + 26 + size + 18, y + 200)
        cr.scale(1.03, 1.03)
        pv.draw_panel(cr, 0, 0)
        cr.restore()
    return draw


def banner(out, covers):
    W, H = 1600, 560
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(s)
    background(cr, W, H)
    hud_corners(cr, W, H)
    text(cr, 160, 26, "USER  //  KONZUMIK", 13, MUTED, spacing=3, weight="Medium")
    tw, _ = text(cr, W - 330, 26, "STATUS", 13, MUTED, spacing=3, weight="Medium")
    cr.arc(W - 330 + tw + 18, 35, 4, 0, 2 * math.pi)
    cr.set_source_rgb(*CYAN)
    cr.fill()
    text(cr, W - 330 + tw + 30, 26, "ONLINE", 13, CYAN, spacing=3, weight="Medium")
    _, th = text(cr, 90, 78, f"KON<span color='{hexc(RED)}'>ZUMIK</span>", 92, TEXT, weight="Black")
    cr.set_source_rgb(*RED)
    cr.rectangle(94, 78 + th + 4, 380, 1.5)
    cr.fill()
    cr.set_source_rgb(*CYAN)
    cr.rectangle(480, 78 + th + 4, 46, 1.5)
    cr.fill()
    text(cr, 94, 78 + th + 22, "tools for my Linux desktop and the games I play", 22, TEXT, weight="Medium")
    text(cr, 94, 78 + th + 58, "RUST · GO · PYTHON  —  FEDORA + HYPRLAND  —  BUILT WITH CLAUDE CODE", 14, MUTED,
         spacing=2.5, weight="Medium")
    tw_, th_ = 330, 156
    gap = (W - 2 * 90 - 4 * tw_) / 3
    for i, (name, img) in enumerate(covers):
        x, y = 90 + i * (tw_ + gap), 340
        chamfer(cr, x, y, tw_, th_, 12)
        cr.save()
        cr.clip_preserve()
        k = tw_ / img.get_width()
        cr.translate(x, y + (th_ - img.get_height() * k) / 2)
        cr.scale(k, k)
        cr.set_source_surface(img, 0, 0)
        cr.get_source().set_filter(cairo.FILTER_GOOD)
        cr.paint()
        cr.restore()
        cr.set_source_rgb(*(RED if i == 0 else RED_DIM))
        cr.set_line_width(1.2)
        cr.stroke()
        text(cr, x, y + th_ + 10, f"{i + 1:02d}  {name.upper()}", 13, MUTED, spacing=2.5, weight="Medium")
    s.write_to_png(str(out))


def main(mat, out):
    mat, out = pathlib.Path(mat), pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    made = []
    made.append(("dotahelper", cover(
        out / "dotahelper.png", 1, "DOTA", "HELPER", "Dota 2 overlay that tells you where to farm next",
        ["farm route by gold per second", "ground paths around every tree", "stacks · double stacks · pulls",
         "idle watch · post-match report"],
        "PYTHON · GTK 4 · WAYLAND · GAME STATE INTEGRATION", dotahelper_visual(), "LIVE  //  RADAR")))
    made.append(("coda", cover(
        out / "coda.png", 2, "CO", "DA", "a terminal spectrum in the colors of the album art",
        ["live system audio via PipeWire", "palette from the cover, k-means in OKLab",
         "smooth color blends between tracks", "4 modes · 90 fps · no tearing"],
        "RUST · KITTY · MPRIS · PIPEWIRE", coda_visual(mat / "coda_sheet.png"), "MODES  //  1–4")))
    made.append(("speedo", cover(
        out / "speedo.png", 3, "SPEE", "DO", "internet speed test for the terminal",
        ["speedometer gauge and big digits", "live graph · ratings for games and calls",
         "speedtest.net servers · 8 connections", "one Go binary, standard library only"],
        "GO · TERMINAL · OOKLA", img_visual(mat / "speedo.png"), "DEMO  //  SIMULATED DATA")))
    made.append(("soundpad", cover(
        out / "soundpad.png", 4, "SOUND", "PAD", "native soundboard and voice changer for Linux",
        ["sounds into a virtual mic for Discord and games", "voice effects + RNNoise noise suppression",
         "global hotkeys · instant replay", "imports Soundpad .spl lists"],
        "RUST · PIPEWIRE / PULSEAUDIO · WAYLAND + X11", img_visual(mat / "soundpad.png", 22), "APP  //  SOUNDS TAB")))
    banner(out / "banner.png", [(n, s) for n, s in made])
    print("готово:", ", ".join(str(out / f"{n}.png") for n, _ in made), out / "banner.png")


if __name__ == "__main__":
    main(*sys.argv[1:3])
