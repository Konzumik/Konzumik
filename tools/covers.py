"""README covers for every project and the profile banner, in Material 3 Expressive style.

Each project gets its own seed color; tools/m3.py turns it into a dynamic color scheme (as Android
does from a wallpaper or album art), in a light and a dark version. GitHub shows the one that matches
the reader's theme through <picture>. Shapes come from the M3 Expressive shape library, type is
Google Sans Flex with rounded terminals.

    LD_PRELOAD=/usr/lib64/libgtk4-layer-shell.so.0 python3 tools/covers.py <materials> <out>

Materials: coda_sheet.png (coda's examples/snapshot sheet, cover: Buckshot & fakemink — Fever),
speedo.png (last frame of speedo's docs/demo.gif), soundpad.png (soundpad-linux docs/screenshot.png),
voorheez.png (cover of Ghost Mountain — VOORHEEZ, for the Discord card). moeclock's digits come from that
repo's tools/fetch-theme.py (tools/themes/, never committed). coda's seed is the cover's
most colorful prominent color. The dotahelper radar is drawn by
dotahelper's own tools/preview.py. Writes <name>-light.png / <name>-dark.png for every cover and
banner-light.png / banner-dark.png.
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import m3  # noqa: E402
import cairo  # noqa: E402

HOME = pathlib.Path.home()
W, H = 1600, 800


# ─────────────────────────────────────────────────────────────── building blocks

def fill(cr, rgb, alpha=1.0):
    cr.set_source_rgba(*rgb, alpha)
    cr.fill()


def chip(cr, x, y, label, sc, style="outlined", size=19, icon=None):
    """M3 chip: pill, 48 px tall. Styles: outlined, tonal (secondary container), tertiary, primary."""
    h = 48
    pad = 22
    icon_w = 30 if icon else 0
    tw, th = m3.measure(cr, label, size, wght=560, rond=100)
    w = tw + 2 * pad + icon_w
    m3.rrect(cr, x, y, w, h, h / 2)
    colors = {
        "outlined": (None, sc.on_surface_variant),
        "tonal": (sc.secondary_container, sc.on_secondary_container),
        "tertiary": (sc.tertiary_container, sc.on_tertiary_container),
        "primary": (sc.primary, sc.on_primary),
    }
    bg, fg = colors[style]
    if bg is None:
        cr.set_source_rgb(*sc.outline_variant)
        cr.set_line_width(2)
        cr.stroke()
    else:
        fill(cr, bg)
    if icon:
        m3.shape_path(cr, icon, x + pad - 4, y + (h - 24) / 2, 24)
        fill(cr, fg)
    m3.text(cr, x + pad + icon_w, y + (h - th) / 2, label, size, fg, wght=560, rond=100)
    return w


def chips(cr, x, y, items, sc, max_w, gap=10):
    """Lays out [(label, style, icon)] left to right, wrapping; returns the bottom y."""
    cx, cy = x, y
    for label, style, icon in items:
        tw, _ = m3.measure(cr, label, 19, wght=560, rond=100)
        w = tw + 44 + (30 if icon else 0)
        if cx > x and cx + w > x + max_w:
            cx, cy = x, cy + 48 + gap
        cx += chip(cr, cx, cy, label, sc, style, icon=icon) + gap
    return cy + 48


def image_in(cr, img, x, y, w, h, r, mode="fit", bg=None, align=(0.5, 0.5)):
    """Paints a cairo surface into a rounded box: `fit` (whole picture on `bg`) or `cover` (crops)."""
    m3.rrect(cr, x, y, w, h, r)
    cr.save()
    cr.clip()
    if bg is not None:
        cr.set_source_rgb(*bg)
        cr.paint()
    iw, ih = img.get_width(), img.get_height()
    k = (min if mode == "fit" else max)(w / iw, h / ih)
    cr.translate(x + (w - iw * k) * align[0], y + (h - ih * k) * align[1])
    cr.scale(k, k)
    cr.set_source_surface(img, 0, 0)
    cr.get_source().set_filter(cairo.FILTER_BEST)
    cr.paint()
    cr.restore()


def image_in_shape(cr, img, shape, x, y, size, rotate=0.0):
    m3.shape_path(cr, shape, x, y, size, rotate)
    cr.save()
    cr.clip()
    iw, ih = img.get_width(), img.get_height()
    k = max(size / iw, size / ih)
    cr.translate(x + (size - iw * k) / 2, y + (size - ih * k) / 2)
    cr.scale(k, k)
    cr.set_source_surface(img, 0, 0)
    cr.get_source().set_filter(cairo.FILTER_BEST)
    cr.paint()
    cr.restore()


def corner_color(img):
    """The picture's own background (its top-left pixel), to pad a fitted screenshot seamlessly."""
    data = img.get_data()
    b, g, r = data[0], data[1], data[2]
    return (r / 255, g / 255, b / 255)


def png(path):
    return cairo.ImageSurface.create_from_png(str(path))


# ─────────────────────────────────────────────────────────────── the cover

BULLETS = ["cookie9", "clover4", "sunny", "flower"]


def cover(out, p, dark):
    sc = m3.Scheme(p["seed"], dark)
    s, cr = m3.surface(W, H)
    cr.set_source_rgb(*sc.surface)
    cr.paint()

    # Expressive background: a big shape peeking out from behind the card, a small accent in the corner.
    m3.shape_path(cr, p["shape"], -170, -190, 560, rotate=p.get("rotate", 12))
    fill(cr, sc.secondary_container)
    m3.shape_path(cr, p["accent"], W - 230, H - 160, 240, rotate=-8)
    fill(cr, sc.tertiary_container)

    # The project itself, in a large rounded card.
    cx, cy, cw, ch = 48, 48, 944, H - 96
    m3.rrect(cr, cx, cy, cw, ch, 48)
    fill(cr, sc.surface_container_high)
    p["visual"](cr, cx + 28, cy + 28, cw - 56, ch - 56, sc)

    # Text column.
    x, cwid = 1048, W - 1048 - 64
    chip(cr, x, 72, p["kind"], sc, "tonal", icon="cookie12")
    size = 116
    while m3.measure(cr, p["name"], size, wght=760, rond=100, spacing=-2)[0] > cwid and size > 60:
        size -= 2
    _, th = m3.text(cr, x - 4, 140, p["name"], size, sc.on_surface, wght=760, rond=100, spacing=-2)
    y = 140 + th + 6
    _, h1 = m3.text(cr, x, y, p["tagline"], 28, sc.on_surface_variant, wght=430, rond=60, width=cwid,
                    line_spacing=1.1)
    y += h1 + 34
    for i, f in enumerate(p["features"]):
        m3.shape_path(cr, BULLETS[i % len(BULLETS)], x, y + 1, 30, rotate=i * 20)
        fill(cr, sc.primary)
        _, fh = m3.text(cr, x + 48, y, f, 22, sc.on_surface, wght=470, rond=40, width=cwid - 48)
        y += max(fh, 32) + 14
    items = [(t, "outlined", None) for t in p["stack"]] + [("Built with Claude Code", "tertiary", "soft_burst")]
    rows, cx_, need = 1, 0, 0
    for label, _, icon in items:  # how many rows the chips take, to pin them to the bottom
        w = m3.measure(cr, label, 19, wght=560, rond=100)[0] + 44 + (30 if icon else 0)
        if cx_ and cx_ + w > cwid:
            rows, cx_ = rows + 1, 0
        cx_ += w + 10
    need = rows * 48 + (rows - 1) * 10
    chips(cr, x, H - 64 - need, items, sc, cwid)
    s.write_to_png(str(out))
    return s


# ─────────────────────────────────────────────────────────────── per-project visuals

def screenshot_visual(path, crop=None):
    def draw(cr, x, y, w, h, sc):
        img = png(path)
        if crop:
            sub = cairo.ImageSurface(cairo.FORMAT_ARGB32, crop[2], crop[3])
            c2 = cairo.Context(sub)
            c2.set_source_surface(img, -crop[0], -crop[1])
            c2.paint()
            img = sub
        image_in(cr, img, x, y, w, h, 28, "fit", bg=corner_color(img))
    return draw


def soundpad_visual(shot):
    """The real window (the list of sounds) and, under it, how sound reaches the virtual microphone."""
    def draw(cr, x, y, w, h, sc):
        img = png(shot)
        sub = cairo.ImageSurface(cairo.FORMAT_ARGB32, 770, 318)
        c2 = cairo.Context(sub)
        c2.set_source_surface(img, 0, 0)
        c2.paint()
        top_h = w * 318 / 770
        image_in(cr, sub, x, y, w, top_h, 28, "fit", bg=corner_color(sub))
        fy = y + top_h + 26
        fh = h - top_h - 26
        m3.rrect(cr, x, fy, w, fh, 28)
        fill(cr, sc.surface_container_highest)

        def node(nx, ny, label, style, icon):
            lw, lh = m3.measure(cr, label, 20, wght=600, rond=100)
            bw = lw + 72
            m3.rrect(cr, nx, ny, bw, 56, 28)
            bg, fg = {"tonal": (sc.secondary_container, sc.on_secondary_container),
                      "primary": (sc.primary, sc.on_primary),
                      "tertiary": (sc.tertiary_container, sc.on_tertiary_container)}[style]
            fill(cr, bg)
            m3.shape_path(cr, icon, nx + 18, ny + 14, 28)
            fill(cr, fg)
            m3.text(cr, nx + 56, ny + (56 - lh) / 2, label, 20, fg, wght=600, rond=100)
            return bw

        cy = fy + fh / 2
        mw = node(x + 26, cy - 70, "Your mic", "tonal", "pill")
        sw = node(x + 26, cy + 14, "Sounds", "tonal", "sunny")
        mx = x + 26 + max(mw, sw) + 70
        vw = node(mx, cy - 28, "Soundpad Microphone", "primary", "cookie9")
        ax = mx + vw + 56
        node(ax, cy - 28, "Discord · games", "tertiary", "heart")
        cr.set_source_rgb(*sc.outline)
        cr.set_line_width(3)
        for sy in (cy - 42, cy + 42):  # two lines merge into the virtual mic
            cr.move_to(x + 26 + max(mw, sw) + 8, sy)
            cr.curve_to(mx - 30, sy, mx - 40, cy, mx - 6, cy)
            cr.stroke()
        cr.move_to(mx + vw + 8, cy)
        cr.line_to(ax - 10, cy)
        cr.stroke()
        for tip in (mx - 4, ax - 8):
            cr.move_to(tip, cy)
            cr.line_to(tip - 12, cy - 8)
            cr.line_to(tip - 12, cy + 8)
            cr.close_path()
            fill(cr, sc.outline)
    return draw


def coda_visual(sheet):
    """examples/snapshot sheet: 2×2 panels 990×513 → four rounded tiles, each with its mode in a chip."""
    panels = [(10, 10), (1010, 10), (10, 543), (1010, 543)]
    names = ["Bars", "Mirror", "Mountains", "Ring"]

    def draw(cr, x, y, w, h, sc):
        src = png(sheet)
        gap = 16
        pw, ph = (w - gap) / 2, (h - gap) / 2
        for i, (sx, sy) in enumerate(panels):
            tx, ty = x + (i % 2) * (pw + gap), y + (i // 2) * (ph + gap)
            sub = cairo.ImageSurface(cairo.FORMAT_ARGB32, 990, 513)
            c2 = cairo.Context(sub)
            c2.set_source_surface(src, -sx, -sy)
            c2.paint()
            image_in(cr, sub, tx, ty, pw, ph, 24, "cover")
            lw, lh = m3.measure(cr, names[i], 17, wght=600, rond=100)
            m3.rrect(cr, tx + 14, ty + 14, lw + 32, 38, 19)
            fill(cr, sc.surface_container_highest, 0.92)
            m3.text(cr, tx + 30, ty + 14 + (38 - lh) / 2, names[i], 17, sc.on_surface, wght=600, rond=100)
    return draw


def dotahelper_visual():
    """Radar and hint panel, drawn by dotahelper's own preview code (tools/preview.py)."""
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

    def draw(cr, x, y, w, h, sc):
        m3.rrect(cr, x, y, w, h, 28)
        fill(cr, (0.06, 0.07, 0.08))
        size = 612
        pv.dh.args.radar = 2600
        pv.draw_radar(cr, x + 22, y + (h - size) / 2, size)
        cr.save()
        cr.translate(x + w - 392, y + h - 150)
        cr.scale(1.42, 1.42)
        pv.draw_panel(cr, 0, 0)
        cr.restore()
    return draw


def discord_visual(cover_art):
    """What friends see: a Discord profile card with the activity, and the member list line."""
    blurple = (0x58 / 255, 0x65 / 255, 0xF2 / 255)
    popout, card, text_c, muted = (0.137, 0.141, 0.157), (0.169, 0.176, 0.192), (0.95, 0.95, 0.96), (0.71, 0.73, 0.76)
    green = (0.137, 0.647, 0.353)

    def draw(cr, x, y, w, h, sc):
        m3.rrect(cr, x, y, w, h, 28)
        fill(cr, (0.118, 0.122, 0.133))
        # Profile popout.
        px, py, pw, ph = x + 36, y + 40, 488, h - 80
        m3.rrect(cr, px, py, pw, ph, 20)
        fill(cr, popout)
        m3.rrect(cr, px, py, pw, 120, 20)
        cr.save()
        cr.clip()
        g = cairo.LinearGradient(px, py, px + pw, py + 120)
        g.add_color_stop_rgb(0, *blurple)
        g.add_color_stop_rgb(1, 0.66, 0.36, 0.93)
        cr.set_source(g)
        cr.paint()
        cr.restore()
        cr.arc(px + 80, py + 128, 58, 0, 2 * math.pi)
        fill(cr, popout)
        m3.shape_path(cr, "cookie12", px + 30, py + 78, 100)
        fill(cr, (0.85, 0.55, 0.6))
        cr.arc(px + 112, py + 162, 16, 0, 2 * math.pi)
        fill(cr, popout)
        cr.arc(px + 112, py + 162, 10, 0, 2 * math.pi)
        fill(cr, green)
        m3.text(cr, px + 30, py + 196, "konzumik", 34, text_c, wght=720, rond=60)
        m3.text(cr, px + 30, py + 242, "Listening to Ghost Mountain", 19, muted, wght=450)
        # Activity.
        ay = py + 296
        m3.rrect(cr, px + 20, ay, pw - 40, 250, 14)
        fill(cr, card)
        m3.text(cr, px + 40, ay + 20, "Listening to Strawberry", 17, muted, wght=650)
        image_in(cr, png(cover_art), px + 40, ay + 58, 120, 120, 12, "cover")
        m3.text(cr, px + 180, ay + 64, "VOORHEEZ", 22, (0.0, 0.66, 0.99), wght=700)
        m3.text(cr, px + 180, ay + 96, "Ghost Mountain", 19, (0.0, 0.66, 0.99), wght=450)
        m3.text(cr, px + 180, ay + 126, "on VOORHEEZ", 16, muted, wght=420)
        bx, bw = px + 40, pw - 80
        m3.rrect(cr, bx, ay + 200, bw, 6, 3)
        fill(cr, (0.31, 0.31, 0.35))
        m3.rrect(cr, bx, ay + 200, bw * 0.42, 6, 3)
        fill(cr, text_c)
        m3.text(cr, bx, ay + 214, "1:05", 15, muted)
        tw, _ = m3.measure(cr, "3:24", 15)
        m3.text(cr, bx + bw - tw, ay + 214, "3:24", 15, muted)
        # Member list and a Quick Settings tile on the right.
        rx, rw = px + pw + 40, x + w - (px + pw + 40) - 40
        m3.rrect(cr, rx, py, rw, 108, 18)
        fill(cr, popout)
        cr.arc(rx + 44, py + 54, 24, 0, 2 * math.pi)
        fill(cr, (0.85, 0.55, 0.6))
        cr.arc(rx + 61, py + 71, 9, 0, 2 * math.pi)
        fill(cr, popout)
        cr.arc(rx + 61, py + 71, 5.5, 0, 2 * math.pi)
        fill(cr, green)
        m3.text(cr, rx + 80, py + 28, "konzumik", 20, text_c, wght=650)
        m3.text(cr, rx + 80, py + 57, "Listening to Ghost Mountain", 14, muted, wght=450)
        ty = py + 140
        m3.rrect(cr, rx, ty, rw, 96, 48)
        fill(cr, sc.primary if not sc.dark else sc.primary_container)
        fg = sc.on_primary if not sc.dark else sc.on_primary_container
        m3.shape_path(cr, "cookie9", rx + 26, ty + 26, 44)
        fill(cr, fg)
        m3.text(cr, rx + 86, ty + 20, "Discord RPC", 21, fg, wght=650, rond=100)
        m3.text(cr, rx + 86, ty + 50, "Music", 17, fg, wght=450, rond=100)
        cy2 = ty + 128
        for label, shape in (("Dota 2", "cookie4"), ("Sleeping", "ghostish"), ("Lo-fi", "flower")):
            lw, lh = m3.measure(cr, label, 18, wght=560, rond=100)
            m3.rrect(cr, rx, cy2, lw + 80, 48, 24)
            fill(cr, sc.secondary_container)
            m3.shape_path(cr, shape, rx + 18, cy2 + 12, 24)
            fill(cr, sc.on_secondary_container)
            m3.text(cr, rx + 54, cy2 + (48 - lh) / 2, label, 18, sc.on_secondary_container, wght=560, rond=100)
            cy2 += 60
    return draw


def _pil_surface(img):
    """PIL RGBA → cairo ARGB32 (premultiplied)."""
    w, h = img.size
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    px = bytearray(img.convert("RGBA").convert("RGBa").tobytes("raw", "BGRa", stride))
    return cairo.ImageSurface.create_for_data(px, cairo.FORMAT_ARGB32, w, h, stride)


def moe_digits(theme):
    """First frames of a Moe-Counter theme, fetched by moeclock's tools/fetch-theme.py (not stored here)."""
    from PIL import Image
    folder = HOME / "Документы" / "moeclock" / "tools" / "themes" / theme
    out = []
    for d in range(10):
        path = next(folder.glob(f"{d}.*"))
        im = Image.open(path)
        im.seek(0)
        out.append(_pil_surface(im))
    return out


def moe_colon(h, scale=1):
    """The widget's pixel colon: white squares with a dark rim."""
    dot = max(2, round(h * 0.11))
    pad = 2 * scale
    w = dot * 2 + pad * 2
    sub = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(sub)
    left = dot // 2 + pad
    for y in (round(h * 0.33), round(h * 0.62)):
        c.rectangle(left - pad, y - pad, dot + 2 * pad, dot + 2 * pad)
        c.set_source_rgba(0, 0, 0, 170 / 255)
        c.fill()
        c.rectangle(left, y, dot, dot)
        c.set_source_rgb(1, 1, 1)
        c.fill()
    return sub


def moe_row(cr, digits, time, x, y, height, colon=True):
    """Draws `time` in a theme with its bottoms on one line; nearest-neighbour when enlarging. Returns the width."""
    th = max(d.get_height() for d in digits)
    k = height / th
    cx = x
    parts = [digits[int(c)] for c in time]
    if colon:
        parts.insert(2, moe_colon(th))
    for img in parts:
        w0, h0 = img.get_width(), img.get_height()
        if k > 1 and abs(k - round(k)) > 1e-6:
            # a fractional enlargement: whole-factor nearest first, then a smooth step down, so pixels stay even
            n = math.ceil(k)
            big = cairo.ImageSurface(cairo.FORMAT_ARGB32, w0 * n, h0 * n)
            c2 = cairo.Context(big)
            c2.scale(n, n)
            c2.set_source_surface(img, 0, 0)
            c2.get_source().set_filter(cairo.FILTER_NEAREST)
            c2.paint()
            src, ks = big, k / n
        else:
            src, ks = img, k
        cr.save()
        cr.translate(cx, y + height - h0 * k)
        cr.scale(ks, ks)
        cr.set_source_surface(src, 0, 0)
        cr.get_source().set_filter(cairo.FILTER_NEAREST if ks >= 1 else cairo.FILTER_GOOD)
        cr.paint()
        cr.restore()
        cx += w0 * k
    return cx - x


def moe_width(digits, time, height, colon=True):
    th = max(d.get_height() for d in digits)
    w = sum(digits[int(c)].get_width() for c in time) + (moe_colon(th).get_width() if colon else 0)
    return w * height / th


def moe_icon(cr, x, y, size):
    """moeclock's own launcher icon (tools/make-icon.py in that repo): a cat-eared sign with a pixel 0."""
    sys.path.insert(0, str(HOME / "Документы" / "moeclock" / "tools"))
    import importlib
    icon = importlib.import_module("make-icon")
    rows = icon.grid()
    m3.shape_path(cr, "circle", x, y, size)
    cr.set_source_rgb(*[int(icon.BACKGROUND[i:i + 2], 16) / 255 for i in (3, 5, 7)])
    cr.fill()
    k = size / 72  # the visible 72 dp of the 108 dp adaptive icon
    ox, oy = x + (size - len(rows[0]) * icon.PX * k) / 2, y + (size - len(rows) * icon.PX * k) / 2
    for key, rx, ry, n in icon.runs(rows, set(icon.COLORS)):
        c = icon.COLORS[key]
        cr.rectangle(ox + rx * icon.PX * k, oy + ry * icon.PX * k, n * icon.PX * k + 0.5, icon.PX * k + 0.5)
        cr.set_source_rgb(*[int(c[i:i + 2], 16) / 255 for i in (3, 5, 7)])
        cr.fill()


def moeclock_visual():
    """A phone with the widget on its home screen, and the theme picker next to it."""
    # konzumik's own setup: booru-lewd (first frames, the girls just hold the signs) and its pixel family
    main = moe_digits("booru-lewd")
    tiles = [(name, main if name == "booru-lewd" else moe_digits(name)) for name in
             ("booru-lewd", "original-new", "gelbooru", "moebooru", "green", "booru-lisu")]

    def draw(cr, x, y, w, h, sc):
        m3.rrect(cr, x, y, w, h, 28)
        fill(cr, sc.surface_container_highest)
        cr.save()
        m3.rrect(cr, x, y, w, h, 28)
        cr.clip()
        # The phone runs off the bottom of the card.
        pw, px, py = 372, x + 34, y + 34
        m3.rrect(cr, px - 10, py - 10, pw + 20, h + 80, 58)
        fill(cr, (0.09, 0.09, 0.1))
        m3.rrect(cr, px, py, pw, h + 60, 48)
        cr.save()
        cr.clip()
        g = cairo.LinearGradient(px, py, px + pw * 0.6, py + h)
        # a mid-dark "wallpaper" in both themes, so the white date and the colon read on it
        tones = (sc.tertiary, sc.primary, sc.secondary) if not sc.dark else \
            (sc.tertiary_container, sc.primary_container, sc.secondary_container)
        for stop, c in zip((0, 0.55, 1), tones):
            g.add_color_stop_rgb(stop, *c)
        cr.set_source(g)
        cr.paint()
        m3.shape_path(cr, "cookie9", px + pw - 170, py + 300, 300, rotate=14)
        fill(cr, (1, 1, 1), 0.10)
        m3.shape_path(cr, "flower", px - 90, py + 470, 220, rotate=-10)
        fill(cr, (0, 0, 0), 0.10)
        white = (1, 1, 1)
        m3.text(cr, px + 30, py + 20, "12:34", 17, white, wght=620)
        cr.arc(px + pw / 2, py + 30, 9, 0, 2 * math.pi)
        fill(cr, (0.05, 0.05, 0.06))
        for i in range(3):
            m3.rrect(cr, px + pw - 92 + i * 22, py + 22, 14, 14, 4)
            fill(cr, white, 0.9)
        # The widget: date and the time at 1:1 (the digits are pixel art).
        dw = moe_width(main, "1234", 150)
        wx = px + (pw - dw) / 2
        tw, _ = m3.measure(cr, "Fri, 5 Dec", 24, wght=560)
        cr.save()
        cr.translate(1, 2)
        m3.text(cr, px + (pw - tw) / 2, py + 86, "Fri, 5 Dec", 24, (0, 0, 0), wght=560)
        cr.restore()
        m3.text(cr, px + (pw - tw) / 2, py + 86, "Fri, 5 Dec", 24, white, wght=560)
        moe_row(cr, main, "1234", wx, py + 128, 150)
        # Home screen icons; ours is in the dock.
        iy = py + 336
        for row in range(2):
            for col in range(4):
                ix = px + 34 + col * 80
                m3.shape_path(cr, "circle", ix, iy + row * 88, 58)
                fill(cr, white, 0.28 if (row + col) % 2 else 0.2)
        dy = py + 520
        m3.rrect(cr, px + 16, dy, pw - 32, 92, 46)
        fill(cr, white, 0.24)
        for col in range(4):
            ix = px + 38 + col * 80
            if col == 1:
                moe_icon(cr, ix, dy + 17, 58)
            else:
                m3.shape_path(cr, "circle", ix, dy + 17, 58)
                fill(cr, white, 0.45)
        cr.restore()

        # Theme picker: tiles like the app's, the selected one outlined.
        gx = px + pw + 40
        gw = x + w - 28 - gx
        cols, rows = 2, 3
        gap = 16
        tw_, th_ = (gw - gap) / cols, (h - 56 - gap * (rows - 1)) / rows
        for i, (name, digits) in enumerate(tiles):
            tx = gx + (i % cols) * (tw_ + gap)
            ty = y + 28 + (i // cols) * (th_ + gap)
            sel = i == 0
            m3.rrect(cr, tx, ty, tw_, th_, 24)
            fill(cr, sc.secondary_container if sel else sc.surface_container_low)
            if sel:
                m3.rrect(cr, tx + 1.5, ty + 1.5, tw_ - 3, th_ - 3, 22.5)
                cr.set_source_rgb(*sc.secondary)
                cr.set_line_width(3)
                cr.stroke()
            box_h = th_ - 66
            dh = min(box_h, box_h * (tw_ - 36) / moe_width(digits, "1234", box_h, colon=False))
            dw = moe_width(digits, "1234", dh, colon=False)
            moe_row(cr, digits, "1234", tx + (tw_ - dw) / 2, ty + 16 + (box_h - dh) / 2, dh, colon=False)
            fg = sc.on_secondary_container if sel else sc.on_surface
            lx = tx + 18
            if sel:
                m3.shape_path(cr, "cookie9", lx, ty + th_ - 40, 22)
                fill(cr, sc.secondary)
                lx += 30
            m3.text(cr, lx, ty + th_ - 42, name, 19, fg, wght=600, rond=100)
        cr.restore()
    return draw


# ─────────────────────────────────────────────────────────────── projects

def phones_visual(shots):
    """Real phone screenshots side by side (status bar cropped off), each as a rounded screen."""
    def draw(cr, x, y, w, h, sc):
        imgs = [png(s) for s in shots]
        gap = 36
        k = min(h / imgs[0].get_height(), (w - gap * (len(imgs) - 1)) / sum(i.get_width() for i in imgs))
        total = sum(i.get_width() for i in imgs) * k + gap * (len(imgs) - 1)
        px = x + (w - total) / 2
        for img in imgs:
            bw, bh = img.get_width() * k, img.get_height() * k
            image_in(cr, img, px, y, bw, bh, 30, "fit")
            px += bw + gap
    return draw


def phonecam_visual(shot):
    """The real window (rendered by GTK in a headless weston), its top and bottom halves side by side."""
    def draw(cr, x, y, w, h, sc):
        img = png(shot)
        iw, ih = img.get_width(), img.get_height()
        cut = round(ih * 0.557)  # right above the «Картинка» section
        end = round(ih * 0.936)  # under the log row; the window is empty below it
        gap = 24
        colw = (w - gap) / 2
        for i, (top, part_h) in enumerate(((0, cut), (cut, end - cut))):
            part = cairo.ImageSurface(cairo.FORMAT_ARGB32, iw, part_h)
            c2 = cairo.Context(part)
            c2.set_source_surface(img, 0, -top)
            c2.paint()
            k = min(colw / iw, h / part_h)
            bw, bh = iw * k, part_h * k
            image_in(cr, part, x + i * (colw + gap) + (colw - bw) / 2, y, bw, bh, 28, "fit")
    return draw


def quietedge_visual(curve=((50, 10), (65, 30), (72, 45)), auto_above=75, idle=(42, 10)):
    """The fan curve itself: CPU °C → fan %, with the zone where Dell's automatic mode takes over."""
    def pct(t):
        if t <= curve[0][0]:
            return curve[0][1]
        for (t1, p1), (t2, p2) in zip(curve, curve[1:]):
            if t <= t2:
                return p1 + (p2 - p1) * (t - t1) / (t2 - t1)
        return curve[-1][1]

    def draw(cr, x, y, w, h, sc):
        m3.rrect(cr, x, y, w, h, 28)
        fill(cr, sc.surface_container_lowest)
        m3.text(cr, x + 36, y + 30, "fan speed", 24, sc.on_surface, wght=640, rond=100)
        m3.text(cr, x + 36, y + 62, "from CPU temperature", 20, sc.on_surface_variant, wght=430, rond=60)

        # Plot area.
        t0, t1, p0, p1 = 30, 85, 0, 70
        px, py, pw, ph = x + 96, y + 128, w - 140, h - 216
        X = lambda t: px + (t - t0) / (t1 - t0) * pw  # noqa: E731
        Y = lambda p: py + ph - (p - p0) / (p1 - p0) * ph  # noqa: E731

        # Dell's zone on the right.
        m3.rrect(cr, X(auto_above), py - 8, px + pw - X(auto_above) + 8, ph + 16, 22)
        fill(cr, sc.tertiary_container)
        lw, _ = m3.measure(cr, "Dell auto", 22, wght=640, rond=100)
        m3.text(cr, X(auto_above) + (px + pw - X(auto_above) - lw) / 2 + 4, py + 18, "Dell auto", 22,
                sc.on_tertiary_container, wght=640, rond=100)

        # Grid and labels.
        cr.set_line_width(2)
        for p in (0, 20, 40, 60):
            cr.move_to(px, Y(p))
            cr.line_to(X(auto_above) - 12, Y(p))
            cr.set_source_rgba(*sc.outline_variant, 0.9)
            cr.stroke()
            m3.text(cr, px - 64, Y(p) - 13, f"{p} %", 19, sc.on_surface_variant, wght=500, rond=60)
        for t in (30, 40, 50, 60, 70, 80):
            m3.text(cr, X(t) - 20, py + ph + 20, f"{t}°", 19, sc.on_surface_variant, wght=500, rond=60)

        # Area under the curve, then the curve itself.
        ts = [t0 + i * 0.5 for i in range(int((auto_above - t0) * 2) + 1)]
        cr.move_to(X(t0), Y(0))
        for t in ts:
            cr.line_to(X(t), Y(pct(t)))
        cr.line_to(X(auto_above), Y(0))
        cr.close_path()
        fill(cr, sc.primary_container, 0.8)
        cr.set_line_width(9)
        cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.set_line_join(cairo.LINE_JOIN_ROUND)
        for i, t in enumerate(ts):
            (cr.move_to if i == 0 else cr.line_to)(X(t), Y(pct(t)))
        cr.set_source_rgb(*sc.primary)
        cr.stroke()

        # Idle point, as on the R730xd.
        it, ip = idle
        m3.shape_path(cr, "cookie9", X(it) - 26, Y(ip) - 26, 52, rotate=10)
        fill(cr, sc.primary)
        cr.arc(X(it), Y(ip), 9, 0, 2 * math.pi)
        fill(cr, sc.on_primary)
        cr.set_line_width(3)
        cr.move_to(X(it), Y(ip) - 26)
        cr.line_to(X(it), Y(ip) - 150)
        cr.set_source_rgb(*sc.primary)
        cr.stroke()
        chip(cr, X(it) - 40, Y(ip) - 198, f"idle {it}° → {ip} % · ~3300 RPM", sc, "primary", size=19)
    return draw


def projects(mat):
    return [
        dict(slug="zet", name="zet", seed="#1F5FBF", kind="Terminal app",
             shape="pentagon", accent="pill", rotate=6,
             tagline="Zagreb trams live in the terminal",
             features=["the tram network in your terminal theme", "big countdown to the next tram at your stop",
                       "new low-floor tram or an old one with steps", "metro-style line strips · live updates"],
             stack=["Go", "GTFS-realtime", "Kitty graphics"], visual=screenshot_visual(mat / "zet.png")),
        dict(slug="phonecam", name="phonecam", seed="#3DDC84", kind="Linux app",
             shape="cookie7", accent="circle",
             tagline="your Android phone's camera as a Linux webcam",
             features=["lens, resolution, up to 240 fps, zoom, flashlight", "settings change live, scrcpy restarts itself",
                       "reconnects by itself over Wi‑Fi", "tells you which app holds the camera"],
             stack=["Python", "GTK 4 · libadwaita", "scrcpy"], visual=phonecam_visual(mat / "phonecam.png")),
        dict(slug="mobile-strawberry", name="mobile strawberry", seed="#D2202F", kind="Android app",
             shape="puffy_diamond", accent="heart", rotate=8,
             tagline="an Android player that looks like Strawberry",
             features=["playlists, tags, play counts from Strawberry", "Strawberry's look, its icons and its strawberry",
                       "coda visualizer, synced lyrics", "widgets · picks up where you left off"],
             stack=["Kotlin", "Jetpack Compose", "Media3"],
             visual=phones_visual([mat / "ms2.png", mat / "ms1.png"])),
        dict(slug="strawberry-remote", name="strawberry remote", seed="#00C2D1", kind="Android app",
             shape="bun", accent="cookie4", rotate=0,
             tagline="a phone remote for Strawberry on your Linux PC",
             features=["now playing with the cover, seek, volume", "every playlist, search across all of them",
                       "headphones ↔ speaker switch", "pairing confirmed on the PC"],
             stack=["Kotlin", "Jetpack Compose", "Python", "MPRIS"],
             visual=phones_visual([mat / "sr1.png", mat / "sr2.png"])),
        dict(slug="vxe-ctl", name="vxe-ctl", seed="#1AA6B7", kind="Linux tool",
             shape="gem", accent="cookie6", rotate=0,
             tagline="VXE / ATK mouse settings on Linux, in the terminal",
             features=["DPI stages, polling rate, lift-off distance", "remap all six buttons, media keys, shortcuts",
                       "writes only what changed · backup first", "battery notifications at 50/20/10/5 %"],
             stack=["Rust", "ratatui", "hidraw"], visual=screenshot_visual(mat / "vxe.png")),
        dict(slug="quietedge", name="quietedge", seed="#007DB8", kind="Homelab tool",
             shape="very_sunny", accent="diamond", rotate=0,
             tagline="a quiet fan curve for Dell PowerEdge",
             features=["fan speed from CPU temperature", "Dell takes over when anything gets hot",
                       "local IPMI: no network, no password", "~3300 RPM at idle instead of ~4100"],
             stack=["Python", "IPMI", "systemd"], visual=quietedge_visual()),
        dict(slug="discord-rpc-android", name="discord rpc", seed="#5865F2", kind="Android app",
             shape="cookie12", accent="clover4",
             tagline="Discord Rich Presence from your phone, music included",
             features=["custom activity, buttons and presets", "the track you play, with cover and links",
                       "live preview of what friends will see", "tile in Quick Settings, back after reboot"],
             stack=["Kotlin", "Jetpack Compose"], visual=discord_visual(mat / "voorheez.png")),
        dict(slug="moeclock", name="moe clock", seed="#D94B7B", kind="Android widget",
             shape="cookie9", accent="heart", rotate=8,
             tagline="a clock widget in Moe-Counter digits",
             features=["28 anime-girl themes, animated ones play", "two themes, a tap on the widget switches",
                       "Material 3 Expressive app, dynamic colour", "lock screen and AOD via a Magisk module"],
             stack=["Kotlin", "Jetpack Compose", "App widget"], visual=moeclock_visual()),
        dict(slug="dotahelper", name="dotahelper", seed="#C23B22", kind="Dota 2 overlay",
             shape="sunny", accent="cookie6",
             tagline="tells you where to farm next, when to stack and when to pull",
             features=["farm route by gold per second", "ground paths around every tree",
                       "stacks · double stacks · pulls", "idle watch · post-match report"],
             stack=["Python", "GTK 4", "Game State Integration"], visual=dotahelper_visual()),
        dict(slug="coda", name="coda", seed="#621D59", kind="Terminal visualizer",
             shape="flower", accent="pill", rotate=0,
             tagline="a terminal spectrum in the colors of the album art",
             features=["live system audio via PipeWire", "palette from the cover, k-means in OKLab",
                       "smooth color blends between tracks", "4 modes · 90 fps · no tearing"],
             stack=["Rust", "Kitty", "MPRIS"], visual=coda_visual(mat / "coda_sheet.png")),
        dict(slug="speedo", name="speedo", seed="#00A3A0", kind="Terminal app",
             shape="soft_burst", accent="cookie9",
             tagline="internet speed test for the terminal",
             features=["speedometer gauge and big digits", "live graph · ratings for games and calls",
                       "speedtest.net servers · 8 connections", "one Go binary, standard library only"],
             stack=["Go", "Ookla servers"], visual=screenshot_visual(mat / "speedo.png")),
        dict(slug="soundpad-linux", name="soundpad", seed="#E8891C", kind="Linux app",
             shape="clover8", accent="arch",
             tagline="native soundboard and voice changer for Linux",
             features=["sounds into a virtual mic for Discord and games", "voice effects + RNNoise",
                       "global hotkeys · instant replay", "imports Soundpad .spl lists"],
             stack=["Rust", "PipeWire", "egui"],
             visual=soundpad_visual(mat / "soundpad.png")),
    ]


# ─────────────────────────────────────────────────────────────── profile banner

# Which part of each cover goes into which shape on the banner: (slug, shape, crop x, y, w, h on the
# cover, banner x, y, size, rotation). A "capsule" is a plain full-rounded rectangle (w × size·0.42).
CLUSTER = [
    ("coda", "cookie12", (592, 412, 308, 308), 862, 46, 256, 0),
    ("dotahelper", "arch", (96, 92, 616, 616), 1136, 30, 262, 0),
    ("speedo", "clover4", (110, 200, 330, 330), 1408, 92, 172, 0),
    ("discord-rpc-android", "sunny", (112, 150, 488, 488), 886, 330, 262, 0),
    ("soundpad-linux", "capsule", (150, 470, 700, 290), 1176, 382, 372, 0),
]


def crop(surface, x, y, w, h):
    sub = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c2 = cairo.Context(sub)
    c2.set_source_surface(surface, -x, -y)
    c2.paint()
    return sub


def banner(out, covers, dark):
    BW, BH = 1600, 640
    sc = m3.Scheme("#E8364A", dark)
    s, cr = m3.surface(BW, BH)
    cr.set_source_rgb(*sc.surface)
    cr.paint()
    # One big tonal shape holds the cluster together.
    m3.shape_path(cr, "cookie9", 900, -120, 800, rotate=10)
    fill(cr, sc.secondary_container)

    m3.text(cr, 84, 92, "konzumik", 168, sc.on_surface, wght=780, rond=100, spacing=-4)
    m3.text(cr, 90, 304, "tools for my Linux desktop, my phone\nand the games I play", 34, sc.on_surface_variant,
            wght=430, rond=60, line_spacing=1.05)
    chips(cr, 90, 436, [("Fedora + Hyprland", "tonal", "clover4"), ("Rust · Go · Python · Kotlin", "outlined", None),
                        ("Built with Claude Code", "tertiary", "soft_burst")], sc, 720)

    for slug, shape, box, x, y, size, rot in CLUSTER:
        img = crop(covers[slug], *box)
        if shape == "capsule":
            w, h = size, size * 0.42
            m3.rrect(cr, x - 8, y - 8, w + 16, h + 16, (h + 16) / 2)
            fill(cr, sc.surface)
            image_in(cr, img, x, y, w, h, h / 2, "cover")
        else:
            m3.shape_path(cr, shape, x - 8, y - 8, size + 16, rot)
            fill(cr, sc.surface)
            image_in_shape(cr, img, shape, x, y, size, rot)
    s.write_to_png(str(out))


def main(mat, out, only=None):
    mat, out = pathlib.Path(mat), pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    made = {True: {}, False: {}}
    for p in projects(mat):
        if only and p["slug"] not in only and "banner" not in only:
            continue
        for dark in (False, True):
            made[dark][p["slug"]] = cover(out / f"{p['slug']}-{'dark' if dark else 'light'}.png", p, dark)
    if not only or "banner" in only:
        for dark in (False, True):
            banner(out / f"banner-{'dark' if dark else 'light'}.png", made[dark], dark)
    print("готово:", out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], set(sys.argv[3:]) or None)
