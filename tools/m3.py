"""Material 3 for cairo: dynamic color (HCT), the M3 Expressive shape library and Google Sans Flex text.

Color is ported from material-color-utilities (typescript/hct/cam16.ts, viewing_conditions.ts,
utils/color_utils.ts; scheme palettes and role tones from dynamiccolor/dynamic_scheme.ts and
color_spec_2021.ts, variant VIBRANT). Shapes follow androidx MaterialShapes.kt: the same vertices,
star parameters and per-corner rounding, drawn with circular fillets (CornerRounding smoothing is
not reproduced). Text uses the Google Sans Flex variable font from tools/fonts (SIL OFL 1.1).
"""
import math
import os
import pathlib

FONTS = pathlib.Path(__file__).with_name("fonts")
# Pango finds Google Sans Flex through a fontconfig file that adds tools/fonts to the system fonts.
os.environ.setdefault("FONTCONFIG_FILE", str(FONTS / "fonts.conf"))

import cairo  # noqa: E402
import gi  # noqa: E402

gi.require_version("Pango", "1.0")
gi.require_version("PangoCairo", "1.0")
from gi.repository import Pango, PangoCairo  # noqa: E402

# ─────────────────────────────────────────────────────────────── color: CAM16 / HCT

WHITE_POINT_D65 = (95.047, 100.0, 108.883)
SRGB_TO_XYZ = ((0.41233895, 0.35762064, 0.18051042),
               (0.2126, 0.7152, 0.0722),
               (0.01932141, 0.11916382, 0.95034478))
XYZ_TO_SRGB = ((3.2413774792388685, -1.5376652402851851, -0.49885366846268053),
               (-0.9691452513005321, 1.8758853451067872, 0.04156585323350521),
               (0.05562093689691305, -0.20395524564742123, 1.0571799111220335))


def _lab_f(t):
    e, kappa = 216.0 / 24389.0, 24389.0 / 27.0
    return t ** (1 / 3) if t > e else (kappa * t + 16) / 116


def _lab_invf(ft):
    e, kappa = 216.0 / 24389.0, 24389.0 / 27.0
    ft3 = ft ** 3
    return ft3 if ft3 > e else (116 * ft - 16) / kappa


def y_from_lstar(lstar):
    return 100.0 * _lab_invf((lstar + 16.0) / 116.0)


def lstar_from_y(y):
    return _lab_f(y / 100.0) * 116.0 - 16.0


def linearized(c255):
    n = c255 / 255.0
    return n / 12.92 * 100.0 if n <= 0.040449936 else ((n + 0.055) / 1.055) ** 2.4 * 100.0


def delinearized(c100):
    n = c100 / 100.0
    d = n * 12.92 if n <= 0.0031308 else 1.055 * n ** (1 / 2.4) - 0.055
    return max(0, min(255, round(d * 255.0)))


class ViewingConditions:
    """ViewingConditions.make() with the library defaults (sRGB, D65, L* 50 background, average surround)."""

    def __init__(self):
        x, y, z = WHITE_POINT_D65
        adapting = (200.0 / math.pi) * y_from_lstar(50.0) / 100.0
        rW = x * 0.401288 + y * 0.650173 + z * -0.051461
        gW = x * -0.250268 + y * 1.204414 + z * 0.045854
        bW = x * -0.002079 + y * 0.048952 + z * 0.953127
        f = 0.8 + 2.0 / 10.0
        c = 0.59 + (0.69 - 0.59) * ((f - 0.9) * 10.0) if f >= 0.9 else 0.525 + (0.59 - 0.525) * ((f - 0.8) * 10.0)
        d = f * (1.0 - (1.0 / 3.6) * math.exp((-adapting - 42.0) / 92.0))
        d = max(0.0, min(1.0, d))
        self.rgbD = [d * (100.0 / w) + 1.0 - d for w in (rW, gW, bW)]
        k = 1.0 / (5.0 * adapting + 1.0)
        k4 = k ** 4
        k4F = 1.0 - k4
        self.fl = k4 * adapting + 0.1 * k4F * k4F * (5.0 * adapting) ** (1 / 3)
        self.n = y_from_lstar(50.0) / y
        self.z = 1.48 + math.sqrt(self.n)
        self.nbb = 0.725 / self.n ** 0.2
        self.ncb = self.nbb
        fac = [((self.fl * D * W) / 100.0) ** 0.42 for D, W in zip(self.rgbD, (rW, gW, bW))]
        rgbA = [(400.0 * v) / (v + 27.13) for v in fac]
        self.aw = (2.0 * rgbA[0] + rgbA[1] + 0.05 * rgbA[2]) * self.nbb
        self.c, self.nc = c, f
        self.fLRoot = self.fl ** 0.25


VC = ViewingConditions()


def _sign(v):
    return -1.0 if v < 0 else (1.0 if v > 0 else 0.0)


def cam16_from_rgb(rgb):
    """(r, g, b) 0..255 → (hue, chroma, J) in CAM16 (Cam16.fromIntInViewingConditions)."""
    lin = [linearized(c) for c in rgb]
    x, y, z = (sum(m * v for m, v in zip(row, lin)) for row in SRGB_TO_XYZ)
    rC = 0.401288 * x + 0.650173 * y - 0.051461 * z
    gC = -0.250268 * x + 1.204414 * y + 0.045854 * z
    bC = -0.002079 * x + 0.048952 * y + 0.953127 * z
    out = []
    for D, C in zip(VC.rgbD, (rC, gC, bC)):
        af = (VC.fl * abs(D * C) / 100.0) ** 0.42
        out.append(_sign(D * C) * 400.0 * af / (af + 27.13))
    rA, gA, bA = out
    a = (11.0 * rA + -12.0 * gA + bA) / 11.0
    b = (rA + gA - 2.0 * bA) / 9.0
    u = (20.0 * rA + 20.0 * gA + 21.0 * bA) / 20.0
    p2 = (40.0 * rA + 20.0 * gA + bA) / 20.0
    hue = math.degrees(math.atan2(b, a)) % 360.0
    ac = p2 * VC.nbb
    j = 100.0 * (ac / VC.aw) ** (VC.c * VC.z)
    hp = hue + 360 if hue < 20.14 else hue
    eHue = 0.25 * (math.cos(math.radians(hp) + 2.0) + 3.8)
    p1 = (50000.0 / 13.0) * eHue * VC.nc * VC.ncb
    t = (p1 * math.hypot(a, b)) / (u + 0.305)
    alpha = t ** 0.9 * (1.64 - 0.29 ** VC.n) ** 0.73
    return hue, alpha * math.sqrt(j / 100.0), j


def _linrgb_from_jch(j, c, h):
    """Cam16.viewed() up to linear sRGB (0..100, may be out of gamut)."""
    if j <= 0:
        return 0.0, 0.0, 0.0
    alpha = 0.0 if c == 0 else c / math.sqrt(j / 100.0)
    t = (alpha / (1.64 - 0.29 ** VC.n) ** 0.73) ** (1.0 / 0.9)
    hRad = math.radians(h)
    eHue = 0.25 * (math.cos(hRad + 2.0) + 3.8)
    ac = VC.aw * (j / 100.0) ** (1.0 / VC.c / VC.z)
    p1 = eHue * (50000.0 / 13.0) * VC.nc * VC.ncb
    p2 = ac / VC.nbb
    hSin, hCos = math.sin(hRad), math.cos(hRad)
    gamma = 23.0 * (p2 + 0.305) * t / (23.0 * p1 + 11.0 * t * hCos + 108.0 * t * hSin)
    a, b = gamma * hCos, gamma * hSin
    rA = (460.0 * p2 + 451.0 * a + 288.0 * b) / 1403.0
    gA = (460.0 * p2 - 891.0 * a - 261.0 * b) / 1403.0
    bA = (460.0 * p2 - 220.0 * a - 6300.0 * b) / 1403.0
    f = []
    for A, D in zip((rA, gA, bA), VC.rgbD):
        base = max(0.0, (27.13 * abs(A)) / (400.0 - abs(A)))
        f.append(_sign(A) * (100.0 / VC.fl) * base ** (1.0 / 0.42) / D)
    rF, gF, bF = f
    x = 1.86206786 * rF - 1.01125463 * gF + 0.14918677 * bF
    y = 0.38752654 * rF + 0.62144744 * gF - 0.00897398 * bF
    z = -0.01584150 * rF - 0.03412294 * gF + 1.04996444 * bF
    return tuple(sum(m * v for m, v in zip(row, (x, y, z))) for row in XYZ_TO_SRGB)


def _y_of(lin):
    return sum(m * v for m, v in zip(SRGB_TO_XYZ[1], lin))


def hct_to_rgb(hue, chroma, tone):
    """Hct.from(hue, chroma, tone): the color with this hue and tone and the most chroma up to `chroma`
    that fits sRGB. Solved by bisection (J for the tone, then chroma for the gamut) instead of the
    library's closed-form HctSolver; the result is the same color within rounding."""
    if tone <= 0.0001:
        return (0, 0, 0)
    if tone >= 99.9999:
        return (255, 255, 255)
    target = y_from_lstar(tone)

    def at(c):
        lo, hi = 0.0001, 100.0
        for _ in range(48):
            mid = (lo + hi) / 2
            if _y_of(_linrgb_from_jch(mid, c, hue)) < target:
                lo = mid
            else:
                hi = mid
        return _linrgb_from_jch((lo + hi) / 2, c, hue)

    def fits(lin):
        return all(-0.01 <= v <= 100.01 for v in lin)

    lin = at(chroma)
    if not fits(lin):
        lo, hi = 0.0, chroma
        for _ in range(32):
            mid = (lo + hi) / 2
            if fits(at(mid)):
                lo = mid
            else:
                hi = mid
        lin = at(lo)
    return tuple(delinearized(v) for v in lin)


class TonalPalette:
    def __init__(self, hue, chroma):
        self.hue, self.chroma = hue % 360.0, chroma
        self._cache = {}

    def tone(self, t):
        if t not in self._cache:
            self._cache[t] = hct_to_rgb(self.hue, self.chroma, t)
        return self._cache[t]


def _rotated_hue(hue, hues, rotations):
    for i in range(len(hues) - 1):
        if hues[i] < hue < hues[i + 1]:
            return (hue + rotations[i]) % 360.0
    return hue


VIBRANT_HUES = [0, 41, 61, 101, 131, 181, 251, 301, 360]


class Scheme:
    """DynamicScheme, spec 2021. Palettes as in variant CONTENT (the seed keeps its own chroma, the way
    Android colors a player from album art): primary = seed hue and chroma, secondary = chroma
    max(c - 32, c / 2), neutrals c / 8 and c / 8 + 4. Tertiary is VIBRANT's rotated hue at chroma 32
    (CONTENT's temperature-based tertiary isn't ported). Roles get the 2021 tones; colors are
    (r, g, b) floats 0..1 for cairo."""

    def __init__(self, seed_hex, dark):
        seed = tuple(int(seed_hex.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
        hue, chroma, _ = cam16_from_rgb(seed)
        self.dark = dark
        self.seed_hue, self.seed_chroma = hue, chroma
        P = TonalPalette(hue, chroma)
        S = TonalPalette(hue, max(chroma - 32.0, chroma * 0.5))
        T = TonalPalette(_rotated_hue(hue, VIBRANT_HUES, [35, 30, 20, 25, 30, 35, 30, 25, 25]), 32.0)
        N = TonalPalette(hue, chroma / 8.0)
        NV = TonalPalette(hue, chroma / 8.0 + 4.0)
        d = dark
        roles = {
            "primary": (P, 80 if d else 40), "on_primary": (P, 20 if d else 100),
            "primary_container": (P, 30 if d else 90), "on_primary_container": (P, 90 if d else 30),
            "secondary": (S, 80 if d else 40), "on_secondary": (S, 20 if d else 100),
            "secondary_container": (S, 30 if d else 90), "on_secondary_container": (S, 90 if d else 30),
            "tertiary": (T, 80 if d else 40), "on_tertiary": (T, 20 if d else 100),
            "tertiary_container": (T, 30 if d else 90), "on_tertiary_container": (T, 90 if d else 30),
            "surface": (N, 6 if d else 98), "on_surface": (N, 90 if d else 10),
            "surface_container_lowest": (N, 4 if d else 100), "surface_container_low": (N, 10 if d else 96),
            "surface_container": (N, 12 if d else 94), "surface_container_high": (N, 17 if d else 92),
            "surface_container_highest": (N, 22 if d else 90),
            "on_surface_variant": (NV, 80 if d else 30),
            "outline": (NV, 60 if d else 50), "outline_variant": (NV, 30 if d else 80),
        }
        for name, (pal, tone) in roles.items():
            setattr(self, name, tuple(v / 255 for v in pal.tone(tone)))
        self.palettes = {"primary": P, "secondary": S, "tertiary": T, "neutral": N, "neutral_variant": NV}


def hexc(rgb):
    return "#%02x%02x%02x" % tuple(round(v * 255) for v in rgb)


# ─────────────────────────────────────────────────────────────── shapes (MaterialShapes.kt)

def _rotate(p, deg, c):
    a = math.radians(deg)
    x, y = p[0] - c[0], p[1] - c[1]
    return (x * math.cos(a) - y * math.sin(a) + c[0], x * math.sin(a) + y * math.cos(a) + c[1])


def _repeat(points, reps, center=(0.5, 0.5), mirroring=False):
    """doRepeat(): points are [(x, y, rounding)]."""
    out = []
    if mirroring:
        angles = [math.degrees(math.atan2(p[1] - center[1], p[0] - center[0])) for p in points]
        dists = [math.hypot(p[0] - center[0], p[1] - center[1]) for p in points]
        actual = reps * 2
        section = 360.0 / actual
        for it in range(actual):
            for index in range(len(points)):
                i = index if it % 2 == 0 else len(points) - 1 - index
                if i > 0 or it % 2 == 0:
                    a = math.radians(section * it + (angles[i] if it % 2 == 0 else section - angles[i] + 2 * angles[0]))
                    out.append((math.cos(a) * dists[i] + center[0], math.sin(a) * dists[i] + center[1], points[i][2]))
    else:
        np_ = len(points)
        for it in range(np_ * reps):
            x, y = _rotate(points[it % np_][:2], (it // np_) * 360.0 / reps, center)
            out.append((x, y, points[it % np_][2]))
    return out


def _star(n, inner, rounding, rotate=0.0):
    """RoundedPolygon.star(numVerticesPerRadius = n, radius = 1, innerRadius, rounding)."""
    pts = []
    for i in range(n * 2):
        r = 1.0 if i % 2 == 0 else inner
        a = math.pi * i / n + math.radians(rotate)
        pts.append((math.cos(a) * r, math.sin(a) * r, rounding))
    return pts


def _regular(n, roundings, rotate=0.0):
    """RoundedPolygon(numVertices = n, radius = 1) with per-vertex rounding."""
    return [(math.cos(2 * math.pi * i / n + math.radians(rotate)), math.sin(2 * math.pi * i / n + math.radians(rotate)),
             roundings[i % len(roundings)]) for i in range(n)]


SHAPES = {
    "circle": lambda: _regular(10, [1.0]),
    "square": lambda: [(0, 0, .3), (1, 0, .3), (1, 1, .3), (0, 1, .3)],
    "slanted": lambda: _repeat([(0.926, 0.970, 0.189), (-0.021, 0.967, 0.187)], 2),
    "arch": lambda: _regular(4, [1.0, 1.0, .2, .2], rotate=-135),
    "pill": lambda: _repeat([(0.961, 0.039, 0.426), (1.001, 0.428, 0.0), (1.000, 0.609, 1.0)], 2, mirroring=True),
    "triangle": lambda: _regular(3, [.2], rotate=-90),
    "diamond": lambda: _repeat([(0.500, 1.096, 0.151), (0.040, 0.500, 0.159)], 2),
    "pentagon": lambda: _repeat([(0.500, -0.009, 0.172), (1.030, 0.365, 0.164), (0.828, 0.970, 0.169)], 1, mirroring=True),
    "gem": lambda: _repeat([(0.499, 1.023, 0.241), (-0.005, 0.792, 0.208), (0.073, 0.258, 0.228),
                            (0.433, -0.000, 0.491)], 1, mirroring=True),
    "sunny": lambda: _star(8, .8, .15),
    "very_sunny": lambda: _repeat([(0.500, 1.080, 0.085), (0.358, 0.843, 0.085)], 8),
    "cookie4": lambda: _repeat([(1.237, 1.236, 0.258), (0.500, 0.918, 0.233)], 4),
    "cookie6": lambda: _repeat([(0.723, 0.884, 0.394), (0.500, 1.099, 0.398)], 6),
    "cookie7": lambda: _star(7, .75, .5, rotate=-90),
    "cookie9": lambda: _star(9, .8, .5, rotate=-90),
    "cookie12": lambda: _star(12, .8, .5, rotate=-90),
    "ghostish": lambda: _repeat([(0.500, 0, 1.0), (1, 0, 1.0), (1, 1.140, 0.254), (0.575, 0.906, 0.253)], 1, mirroring=True),
    "clover4": lambda: _repeat([(0.500, 0.074, 0.0), (0.725, -0.099, 0.476)], 4, mirroring=True),
    "clover8": lambda: _repeat([(0.500, 0.036, 0.0), (0.758, -0.101, 0.209)], 8),
    "burst": lambda: _repeat([(0.500, -0.006, 0.006), (0.592, 0.158, 0.006)], 12),
    "soft_burst": lambda: _repeat([(0.193, 0.277, 0.053), (0.176, 0.055, 0.053)], 10),
    "boom": lambda: _repeat([(0.457, 0.296, 0.007), (0.500, -0.051, 0.007)], 15),
    "flower": lambda: _repeat([(0.370, 0.187, 0.0), (0.416, 0.049, 0.381), (0.479, 0.001, 0.095)], 8, mirroring=True),
    "puffy_diamond": lambda: _repeat([(0.870, 0.130, 0.146), (0.818, 0.357, 0.0), (1.000, 0.332, 0.853)], 4,
                                     mirroring=True),
    "bun": lambda: _repeat([(0.796, 0.500, 0.0), (0.853, 0.518, 1.0), (0.992, 0.631, 1.0), (0.968, 1.000, 1.0)], 2,
                           mirroring=True),
    "heart": lambda: _repeat([(0.500, 0.268, 0.016), (0.792, -0.066, 0.958), (1.064, 0.276, 1.0),
                              (0.501, 0.946, 0.129)], 1, mirroring=True),
}


def _round_corners(verts, steps=18):
    """Polygon with circular fillets: each corner cuts `r / tan(θ/2)` from its edges; when two cuts
    don't fit on an edge both shrink in proportion (as RoundedPolygon does). Returns a point list."""
    n = len(verts)
    pts = [(v[0], v[1]) for v in verts]
    cuts, info = [], []
    for i in range(n):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % n]
        a = (p0[0] - p1[0], p0[1] - p1[1])
        b = (p2[0] - p1[0], p2[1] - p1[1])
        la, lb = math.hypot(*a), math.hypot(*b)
        if la < 1e-9 or lb < 1e-9:
            cuts.append(0.0)
            info.append(None)
            continue
        cosang = max(-1.0, min(1.0, (a[0] * b[0] + a[1] * b[1]) / (la * lb)))
        theta = math.acos(cosang)
        r = verts[i][2]
        cut = 0.0 if r <= 0 or theta < 1e-6 or theta > math.pi - 1e-6 else r / math.tan(theta / 2)
        cuts.append(cut)
        info.append((a, b, la, lb, theta))
    scale = [1.0] * n
    for i in range(n):  # edge i → i+1
        j = (i + 1) % n
        length = math.hypot(pts[j][0] - pts[i][0], pts[j][1] - pts[i][1])
        need = cuts[i] + cuts[j]
        if need > length > 0:
            k = length / need
            scale[i] = min(scale[i], k)
            scale[j] = min(scale[j], k)
    out = []
    for i in range(n):
        p1 = pts[i]
        if info[i] is None or cuts[i] == 0:
            out.append(p1)
            continue
        a, b, la, lb, theta = info[i]
        cut = cuts[i] * scale[i]
        r = cut * math.tan(theta / 2)
        ua, ub = (a[0] / la, a[1] / la), (b[0] / lb, b[1] / lb)
        t1 = (p1[0] + ua[0] * cut, p1[1] + ua[1] * cut)
        t2 = (p1[0] + ub[0] * cut, p1[1] + ub[1] * cut)
        bis = (ua[0] + ub[0], ua[1] + ub[1])
        bl = math.hypot(*bis)
        if bl < 1e-9:
            out.append(p1)
            continue
        dist = r / math.sin(theta / 2)
        c = (p1[0] + bis[0] / bl * dist, p1[1] + bis[1] / bl * dist)
        a1 = math.atan2(t1[1] - c[1], t1[0] - c[0])
        a2 = math.atan2(t2[1] - c[1], t2[0] - c[0])
        d = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi  # the short way round
        for s in range(steps + 1):
            ang = a1 + d * s / steps
            out.append((c[0] + math.cos(ang) * r, c[1] + math.sin(ang) * r))
    return out


_shape_cache = {}


def shape_points(name):
    """The shape outline normalized into the unit square (RoundedPolygon.normalized())."""
    if name not in _shape_cache:
        pts = _round_corners(SHAPES[name]())
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        s = 1.0 / max(w, h)
        ox, oy = (1 - w * s) / 2 - min(xs) * s, (1 - h * s) / 2 - min(ys) * s
        _shape_cache[name] = [(x * s + ox, y * s + oy) for x, y in pts]
    return _shape_cache[name]


def shape_path(cr, name, x, y, size, rotate=0.0, sy=1.0):
    """Adds the shape at (x, y) sized `size` (a `sy` ≠ 1 stretches it vertically) as a closed path."""
    pts = shape_points(name)
    cx, cy = x + size / 2, y + size * sy / 2
    a = math.radians(rotate)
    cr.new_path()
    for i, (px, py) in enumerate(pts):
        dx, dy = (px - 0.5) * size, (py - 0.5) * size * sy
        X = cx + dx * math.cos(a) - dy * math.sin(a)
        Y = cy + dx * math.sin(a) + dy * math.cos(a)
        (cr.move_to if i == 0 else cr.line_to)(X, Y)
    cr.close_path()


def rrect(cr, x, y, w, h, r):
    """Rounded rectangle (r is clamped to half the shorter side, like CornerSize.Full)."""
    r = min(r, w / 2, h / 2)
    cr.new_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


# ─────────────────────────────────────────────────────────────── type (Google Sans Flex)

FAMILY = "Google Sans Flex"


def layout(cr, markup, size, wght=400, rond=0, wdth=100, opsz=None, spacing=0.0, width=None, align="left",
           line_spacing=None):
    lay = PangoCairo.create_layout(cr)
    axes = f"wght={wght},ROND={rond},wdth={wdth},opsz={opsz if opsz is not None else max(6, min(144, size * 0.75))}"
    desc = Pango.FontDescription.from_string(f"{FAMILY} {size}px")
    desc.set_variations(axes)
    lay.set_font_description(desc)
    if spacing:
        markup = f"<span letter_spacing='{int(spacing * Pango.SCALE)}'>{markup}</span>"
    lay.set_markup(markup, -1)
    if width is not None:
        lay.set_width(int(width * Pango.SCALE))
        lay.set_wrap(Pango.WrapMode.WORD)
    if line_spacing is not None:
        lay.set_line_spacing(line_spacing)
    lay.set_alignment({"left": Pango.Alignment.LEFT, "center": Pango.Alignment.CENTER,
                       "right": Pango.Alignment.RIGHT}[align])
    return lay


def text(cr, x, y, markup, size, rgb, **kw):
    """Draws text with its top-left at (x, y); returns (width, height) in px."""
    lay = layout(cr, markup, size, **kw)
    cr.move_to(x, y)
    cr.set_source_rgb(*rgb)
    PangoCairo.show_layout(cr, lay)
    return lay.get_pixel_size()


def measure(cr, markup, size, **kw):
    return layout(cr, markup, size, **kw).get_pixel_size()


def surface(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    return s, cairo.Context(s)
