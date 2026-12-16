#!/usr/bin/env python3
"""The carrier's floorplan: where the K26 module and the three CostasLink-FMC cards sit, as numbers.

The card's own geometry (outline, FMC connector, mounting holes, jacks) is read from the card's repository, never
copied: CARD_REPO (default: the sibling directory ../CostasLink-FMC) must hold its gen/floorplan.py. A card that
grows or moves a jack moves here on the next run.

Frame: millimetres, x east, y north, origin at the carrier's south-west corner. The south edge is the panel (power,
network, USB, SFP, debug). The three sites face west, north and east, so that every FMC connector lies beside the
module: the latency path from an FPGA pin to a card is as short as the three cards' rear edges allow (PLAN.md 4).

    python3 gen/floorplan.py          prints the frame and runs the checks; exits 1 if a check fails
"""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARD_REPO = os.environ.get("CARD_REPO", os.path.join(os.path.dirname(HERE), "CostasLink-FMC"))


def _card():
    path = os.path.join(CARD_REPO, "gen", "floorplan.py")
    spec = importlib.util.spec_from_file_location("card_floorplan", path)
    m = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    try:
        spec.loader.exec_module(m)
    finally:
        sys.path.pop(0)
    return m


C = _card()
CARD_L, CARD_W = C.L, C.W                  # 168 x 68.5: the card's length (connector to antennas) and width
CARD_STD = 76.5                            # the standard module's depth: the part over a standard carrier
CARD_CONN = C.A["J101"][:2]                # the card's FMC connector, card frame
CARD_HOLES = list(C.HOLES_STD) + list(C.HOLES_OVER)
CARD_JACKS = {r: xy for r, xy in C.JACK_AT.items()} if hasattr(C, "JACK_AT") else {}
WRENCH = 16.0                              # torque-wrench rule: jack centres at least this far apart

# --- the module (AMD Kria K26; docs/research/K26_FACTS.md 1.1). Its long side runs east-west, so that its two
# connectors (66.612 mm apart along that side) stand one beside the west site and one beside the east site. ---
SOM_W, SOM_H = 77.0, 60.0
SOM_CONN_DX = 66.612 / 2                   # each connector's centre from the module's centre, along x
SOM_CONN_LEN = 60 * 0.635                  # 60 positions at 0.635 mm, along y
GAP = 1.0                                  # a card's rear edge to the module's outline, and card to card

# --- where things are. CX, CY: the module's centre. The west and east cards are centred on CY, so their FMC
# connectors face the module's connectors; the north card is shifted east toward SOM240_2, whose bank (HPC) it
# uses, as far as a GAP to the east card allows. ---
PANEL = 36.0                               # the south strip for the panel connectors
CX = CARD_STD + GAP + SOM_W / 2
CY = PANEL + 2.0 + CARD_W / 2              # the side cards' south edges 2 mm above the panel strip
SOM = (CX - SOM_W / 2, CY - SOM_H / 2, CX + SOM_W / 2, CY + SOM_H / 2)
N_SHIFT = (SOM_W + 2 * GAP - CARD_W) / 2 - GAP   # 3.25 mm: the side cards reach 4.25 mm north of the module,
                                                 # so the north card's corner must clear the east card's by GAP
CARRIER_W = 2 * (CARD_STD + GAP) + SOM_W
CARRIER_H = SOM[3] + GAP + CARD_STD
SOM_CONN = {"SOM240_1": (CX - SOM_CONN_DX, CY), "SOM240_2": (CX + SOM_CONN_DX, CY)}

# Each site: rotation of the card frame (degrees, x toward the card's antennas) and the carrier point of the card's
# origin (the rear edge's y = 0 corner), and the module's bank and connector that serve it (PLAN.md 5).
H = CARD_W / 2
SITES = {
    "W": (180, (SOM[0] - GAP, CY + H)),
    "N": (90, (CX + N_SHIFT + H, SOM[3] + GAP)),
    "E": (0, (SOM[2] + GAP, CY - H)),
}
BANK = {"W": ("HPA", "SOM240_1"), "E": ("HPB", "SOM240_2"), "N": ("HPC", "SOM240_2")}


def to_carrier(site, x, y):
    rot, (ox, oy) = SITES[site]
    c, s = round(math.cos(math.radians(rot))), round(math.sin(math.radians(rot)))
    return (ox + c * x - s * y, oy + s * x + c * y)


def card_box(site, x0=0.0, x1=None):
    """The card's outline from x0 to x1 (card frame) as a carrier box (x0, y0, x1, y1)."""
    x1 = CARD_L if x1 is None else x1
    pts = [to_carrier(site, x, y) for x in (x0, x1) for y in (0.0, CARD_W)]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def _overlap(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]) > 1e-6 and min(a[3], b[3]) - max(a[1], b[1]) > 1e-6


def _gap(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0.0)
    dy = max(a[1] - b[3], b[1] - a[3], 0.0)
    return math.hypot(dx, dy) if dx and dy else max(dx, dy)


def checks():
    bad = []
    boxes = {s: card_box(s) for s in SITES}
    for i, a in enumerate(SITES):
        for b in list(SITES)[i + 1:]:
            if _overlap(boxes[a], boxes[b]):
                bad.append("cards %s and %s overlap" % (a, b))
        if _overlap(boxes[a], SOM):
            bad.append("card %s overlaps the module" % a)
        for b in list(SITES)[i + 1:]:
            g = _gap(boxes[a], boxes[b])
            if g < GAP - 1e-6:
                bad.append("cards %s and %s %.2f mm apart" % (a, b, g))
    jacks = [(s, r, to_carrier(s, *xy)) for s in SITES for r, xy in CARD_JACKS.items()]
    worst = None
    for i, (sa, ra, pa) in enumerate(jacks):
        for sb, rb, pb in jacks[i + 1:]:
            if sa == sb:
                continue                       # the card's own rule holds on the card
            d = math.dist(pa, pb)
            if worst is None or d < worst[0]:
                worst = (d, sa + ":" + ra, sb + ":" + rb)
            if d < WRENCH:
                bad.append("jacks %s:%s and %s:%s %.1f mm apart" % (sa, ra, sb, rb, d))
    return bad, worst


def conn_centres():
    return {s: to_carrier(s, *CARD_CONN) for s in SITES}


if __name__ == "__main__":
    print("carrier %.1f x %.1f mm; module %s; its centre (%.2f, %.2f)" % (CARRIER_W, CARRIER_H, SOM, CX, CY))
    for s, p in conn_centres().items():
        q = SOM_CONN[BANK[s][1]]
        print("  site %s (%s on %s): FMC connector centre (%.2f, %.2f), %.1f mm from %s's centre; card box %s"
              % (s, BANK[s][0], BANK[s][1], p[0], p[1], math.dist(p, q), BANK[s][1],
                 tuple(round(v, 2) for v in card_box(s))))
    bad, worst = checks()
    if worst:
        print("  nearest jacks on different cards: %s and %s, %.1f mm" % (worst[1], worst[2], worst[0]))
    for b in bad:
        print("FLOORPLAN:", b)
    sys.exit(1 if bad else 0)
