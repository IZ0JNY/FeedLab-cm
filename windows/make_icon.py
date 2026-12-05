"""Draw cm-FeedLab's icon (a dish with its feed and a «cm» badge) and EMELab's (the same dish looking at the Moon) and write
windows/feedlab.ico and windows/emelab.ico (PNG-compressed ICO).  python windows/make_icon.py [feedlab|emelab]"""
import io
import struct
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Polygon  # noqa: E402


PREFIX, BADGE, UNIT = "cm-", "#f2a900", "cm"   # cm-FeedLab (Ivan 2026-12-05); mm-FeedLab: "mm-", "#5bc0f0", "mm"


def _title(fig, ax, prefix, color):
    """«cm-FeedLab» across the top: the prefix in the badge colour, «FeedLab» in white, centred as one word."""
    kw = dict(va="center", fontsize=7.6, fontweight="bold", family="DejaVu Sans")
    a = ax.text(0, 0.83, prefix, color=color, ha="left", **kw)
    b = ax.text(0, 0.83, "FeedLab", color="#e8eef4", ha="left", **kw)
    r = fig.canvas.get_renderer()
    inv = ax.transData.inverted()
    (x0, _), (x1, _) = inv.transform(a.get_window_extent(r).get_points())
    (y0, _), (y1, _) = inv.transform(b.get_window_extent(r).get_points())
    wa, wb = x1 - x0, y1 - y0
    start = 0.5 - (wa + wb) / 2
    a.set_x(start); b.set_x(start + wa)


def draw(size: int, moon: bool = False, lsc: bool = False) -> bytes:
    fig = plt.figure(figsize=(1, 1), dpi=size)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    fig.patch.set_alpha(0)
    ax.add_patch(FancyBboxPatch((0.04, 0.04), 0.92, 0.92, boxstyle="round,pad=0,rounding_size=0.2",
                                fc="#1d1b3a" if moon else "#12324f", ec="none"))
    if moon:                                    # full Moon with two maria, up-right
        from matplotlib.patches import Circle
        ax.add_patch(Circle((0.80, 0.80), 0.12, fc="#f4efd8", ec="none"))
        ax.add_patch(Circle((0.77, 0.83), 0.035, fc="#d8d0b0", ec="none"))
        ax.add_patch(Circle((0.84, 0.76), 0.025, fc="#d8d0b0", ec="none"))
    title = lsc and size >= 48                 # «FeedLab» on top: dish drawn smaller below it (Ivan)
    dax = ax
    if title:
        dax = fig.add_axes([0.12, 0.04, 0.74, 0.74])
        dax.set_xlim(0, 1); dax.set_ylim(0, 1); dax.axis("off")
        _title(fig, ax, PREFIX, BADGE)
    y = np.linspace(-0.38, 0.38, 80)
    x = 0.16 + 1.25 * y ** 2                    # reflector, concave to the right
    outer = np.c_[x, 0.5 + y]
    inner = np.c_[x + 0.05 + 0.08 * (1 - (y / 0.38) ** 2), 0.5 + y][::-1]
    dax.add_patch(Polygon(np.vstack([outer, inner]), closed=True, fc="#e8eef4", ec="none"))
    lw = max(0.8, min(size, 256) / 90)          # points; capped so big PNGs keep thin arms
    xf = 0.70                                   # focus
    for yy in (0.38, -0.38):
        dax.plot([0.16 + 1.25 * yy ** 2 + 0.03, xf + 0.08], [0.5 + yy * 0.97, 0.5], color="#7f95ab", lw=lw)
    # feed horn: wide aperture toward the dish
    dax.add_patch(Polygon([[xf - 0.04, 0.39], [xf - 0.04, 0.61], [xf + 0.10, 0.545], [xf + 0.10, 0.455]], closed=True,
                         fc="#f2a900", ec="none"))
    dax.add_patch(Polygon([[xf + 0.10, 0.47], [xf + 0.10, 0.53], [xf + 0.17, 0.53], [xf + 0.17, 0.47]], closed=True,
                         fc="#f2a900", ec="none"))
    oax = fig.add_axes([0, 0, 1, 1])           # overlay, so the badge stays above the dish
    oax.set_xlim(0, 1); oax.set_ylim(0, 1); oax.axis("off")
    if lsc:                                     # «cm» badge bottom right (Ivan 2026-12-05: «meglio prima»)
        if size >= 32:
            # sizes in points on a 1-inch figure (72 pt = whole icon), so the badge scales with the icon
            oax.add_patch(FancyBboxPatch((0.60, 0.10), 0.25, 0.12, boxstyle="round,pad=0,rounding_size=0.03",
                                        fc=BADGE, ec="#12324f", lw=0.7, zorder=5))
            oax.text(0.725, 0.16, UNIT, ha="center", va="center", color="#12324f", fontsize=4.6,
                    fontweight="bold", family="DejaVu Sans", zorder=6)
        else:                                   # too small for letters: a coloured band at the bottom
            oax.add_patch(FancyBboxPatch((0.04, 0.04), 0.92, 0.22, boxstyle="round,pad=0,rounding_size=0.08",
                                        fc=BADGE, ec="none", zorder=5))
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=size, transparent=True)
    plt.close(fig)
    return buf.getvalue()


def main(which: str = "feedlab"):
    sizes = [16, 24, 32, 48, 64, 128, 256]
    pngs = [draw(s, moon=which == "emelab", lsc=which == "feedlab") for s in sizes]
    head = struct.pack("<HHH", 0, 1, len(sizes))
    off = 6 + 16 * len(sizes)
    entries, data = b"", b""
    for s, p in zip(sizes, pngs):
        entries += struct.pack("<BBBBHHII", s % 256, s % 256, 0, 0, 1, 32, len(p), off + len(data))
        data += p
    out = Path(__file__).with_name(f"{which}.ico")
    out.write_bytes(head + entries + data)
    Path(__file__).with_name(f"{which}_256.png").write_bytes(pngs[-1])
    print(out, out.stat().st_size)


if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else "feedlab")
