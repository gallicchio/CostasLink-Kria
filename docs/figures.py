#!/usr/bin/env python3
"""The carrier's figures, drawn from gen/floorplan.py (which reads the card's own repository).

    python3 docs/figures.py        writes docs/img/floorplan.svg and .png

The connector bodies are drawn to indicative sizes until their footprints are placed; every position comes from
the floorplan module.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "gen"))
import floorplan as F                                   # noqa: E402

IMG = os.path.join(ROOT, "docs", "img")
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
SURFACE, INK, INK2, GRID, AXIS = "#ffffff", "#191919", "#666666", "#e7e7e7", "#c2c2c2"


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
                         "font.family": "DejaVu Sans", "font.size": 9, "svg.fonttype": "path"})
    return plt


def _save(fig, name):
    import matplotlib.pyplot as plt
    os.makedirs(IMG, exist_ok=True)
    plt.rcParams["svg.hashsalt"] = name
    fig.savefig(os.path.join(IMG, name + ".svg"), format="svg", bbox_inches="tight", pad_inches=0.1,
                metadata={"Date": None})
    fig.savefig(os.path.join(IMG, name + ".png"), dpi=110, bbox_inches="tight", pad_inches=0.1,
                metadata={"Software": None})
    plt.close(fig)
    print("wrote docs/img/%s.svg and .png" % name)


def _rect(ax, box, **kw):
    from matplotlib.patches import Rectangle
    ax.add_patch(Rectangle((box[0], box[1]), box[2] - box[0], box[3] - box[1], **kw))


def floorplan():
    plt = _plt()
    xs = [F.card_box(s)[i] for s in F.SITES for i in (0, 2)] + [0, F.CARRIER_W]
    ys = [F.card_box(s)[i] for s in F.SITES for i in (1, 3)] + [0, F.CARRIER_H]
    top = max(ys) + 24
    fig, ax = plt.subplots(figsize=((max(xs) - min(xs)) / 38, (top - min(ys)) / 38))
    ax.set_aspect("equal")
    ax.axis("off")
    # the carrier and its panel strip
    _rect(ax, (0, 0, F.CARRIER_W, F.CARRIER_H), facecolor="#f3f6f3", edgecolor=INK, lw=1.4, zorder=1)
    _rect(ax, (0, 0, F.CARRIER_W, F.PANEL), facecolor="#e9eee9", edgecolor="none", zorder=1)
    ax.text(F.CARRIER_W / 2, F.PANEL / 2, "panel: 2 x Ethernet (one with PoE), 2 x SFP+, 4 x USB 3, USB-C JTAG and UARTs,\n"
            "microSD, 12 V in, 10 MHz and 1 pps in (SMA)", ha="center", va="center", color=INK2, fontsize=8, zorder=2)
    # the module and its connectors
    _rect(ax, F.SOM, facecolor="#dbe9fa", edgecolor=BLUE, lw=1.2, zorder=3)
    ax.text(F.CX, F.CY + 17, "K26 module\n77 x 60 mm", ha="center", va="center", color=BLUE, fontsize=9,
            fontweight="bold", zorder=4)
    banks = {"SOM240_1": "HPA  HDA\nJTAG  MIO", "SOM240_2": "HPB  HPC\nHDB  HDC\nGTH"}
    for name, (x, y) in F.SOM_CONN.items():
        _rect(ax, (x - 2.5, y - F.SOM_CONN_LEN / 2, x + 2.5, y + F.SOM_CONN_LEN / 2), facecolor=BLUE,
              edgecolor="none", zorder=4)
        dx = 4 if x < F.CX else -4
        ax.text(x + dx, F.CY - 8, name + "\n" + banks[name], ha="left" if dx > 0 else "right", va="center",
                color=INK, fontsize=7, zorder=4, linespacing=1.15)
    # the cards
    for s in F.SITES:
        std, over = F.card_box(s, 0, F.CARD_STD), F.card_box(s, F.CARD_STD, F.CARD_L)
        _rect(ax, std, facecolor="none", edgecolor=ORANGE, lw=1.3, zorder=5)
        _rect(ax, over, facecolor="#fdf0e8", edgecolor=ORANGE, lw=1.0, ls=(0, (4, 3)), zorder=0)
        cx, cy = F.to_carrier(s, *F.CARD_CONN)
        rot = F.SITES[s][0]
        along_y = rot in (0, 180)
        hl, hw = 28, 4
        box = (cx - hw, cy - hl, cx + hw, cy + hl) if along_y else (cx - hl, cy - hw, cx + hl, cy + hw)
        _rect(ax, box, facecolor=ORANGE, edgecolor="none", alpha=0.85, zorder=6)
        for r, xy in F.CARD_JACKS.items():
            px, py = F.to_carrier(s, *xy)
            ax.plot(px, py, "o", ms=3.2, mfc=SURFACE, mec=INK2, mew=0.8, zorder=6)
        for xy in F.CARD_HOLES:
            px, py = F.to_carrier(s, *xy)
            ax.plot(px, py, "+", ms=5, color=INK, mew=0.9, zorder=6)
        mx, my = F.to_carrier(s, F.CARD_STD + (F.CARD_L - F.CARD_STD) / 2, F.CARD_W / 2)
        bank = F.BANK[s][0]
        label = {"W": "site W (%s)\nradio" % bank}.get(s, "site %s (%s)\ncomplete card" % (s, bank))
        ax.text(mx, my, label + "\noverhang 91.5 mm", ha="center", va="center", color=ORANGE, fontsize=8.5,
                fontweight="bold", zorder=7, bbox=dict(boxstyle="round,pad=0.25", fc=SURFACE, ec="none", alpha=0.9))
    for txt, (x, y) in (("power", (F.CARD_STD / 2, (F.SOM[3] + F.CARRIER_H) / 2)),
                        ("clocks, SFP+", (F.CARRIER_W - F.CARD_STD / 2, (F.SOM[3] + F.CARRIER_H) / 2))):
        ax.text(x, y, txt, ha="center", va="center", color=INK2, fontsize=8, style="italic", zorder=2)
    ax.text(min(xs), top, "CostasLink-Kria: the K26 and three CostasLink-FMC cards (mm, top view)",
            ha="left", va="top", color=INK, fontsize=11, fontweight="bold")
    ax.text(min(xs), top - 9, "orange: a card, solid over the carrier and dashed where it overhangs; "
            "circles: its SMA jacks; +: its mounting holes", ha="left", va="top", color=INK2, fontsize=8)
    ax.set_xlim(min(xs) - 2, max(xs) + 2)
    ax.set_ylim(min(ys) - 2, top + 2)
    _save(fig, "floorplan")


if __name__ == "__main__":
    floorplan()
