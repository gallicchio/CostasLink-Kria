#!/usr/bin/env python3
"""Do three CostasLink-FMC cards fit on one K26 module's PL pins, and at what latency? (PLAN.md 5)

Reads the card's FMC signal table from the card's own repository (CARD_REPO, default ../CostasLink-FMC:
gen/fmc_pins.py), never a copy, and the module's banks from docs/research/K26_FACTS.md section 1.2 (written out
below with their sources). For each plan it fills each site's HP bank in latency order, puts the rest on HD pins,
and prints:
  - pins used in every bank, and whether the plan fits;
  - every latency-path signal that lands on an HD pin, with what the HD buffer costs (DS925, K26_FACTS 2);
  - what the plan leaves out.

    python3 tools/pin_budget.py              all plans
    python3 tools/pin_budget.py PLAN          one plan; exits 1 if it does not fit

Rules (K26_FACTS.md 1.3 and 2):
  - an LVDS output exists only on HP (no LVDS driver on HD);
  - HP banks stop at 1.8 V, which is the cards' VADJ: every bank that serves a card runs at 1.8 V;
  - an HD bank receives LVDS at 1.8 V with an external 100 ohm resistor, at +0.46 ns; an LVCMOS18 output on HD
    costs +1.62 ns, an input +0.50 ns;
  - a clock goes on a GC pin (HP) or an HDGC pin (HD).
"""
import collections
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARD_REPO = os.environ.get("CARD_REPO", os.path.join(os.path.dirname(HERE), "CostasLink-FMC"))


def _card_table():
    path = os.path.join(CARD_REPO, "gen", "fmc_pins.py")
    spec = importlib.util.spec_from_file_location("card_fmc_pins", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


P = _card_table()
LAT = set(P.FAST)                                   # the card's latency groups: challenge and answer legs

# The module's PL banks (DS987 v1.6 "Functional Interfaces" Table 1 and the SOM240 signal tables).
HP = {"HPA": ("SOM240_1", 16), "HPB": ("SOM240_2", 21), "HPC": ("SOM240_2", 21)}      # pairs
HD = {"HDA": ("SOM240_1", 21), "HDB": ("SOM240_2", 24), "HDC": ("SOM240_2", 24)}      # pins
HDGC_PER_BANK = 8
# What an HD pin costs against an HP pin, ns (DS925 v1.30, -2 at 0.72 V: TINBUF/TOUTBUF, K26_FACTS 2).
HD_COST = {("lvds", "in"): 0.46, ("se", "in"): 0.50, ("se", "out"): 1.62}


def signals():
    out = []
    for sig, fmc, kind, d, grp, what in P.T:
        out.append(dict(sig=sig, fmc=fmc, kind=kind, dir="in" if d == P.M2C else "out", grp=grp,
                        clock=grp == P.CLOCK, lat=grp in LAT, what=what))
    return out


def hp_rank(s):
    """Order in which a site's signals claim its HP bank: what must be HP first, then latency, cheapest-to-lose
    last within each step."""
    if s["kind"] == "lvds" and s["dir"] == "out":
        return 0                                    # transmit pairs: HP or nothing
    if s["lat"] and s["dir"] == "out":
        return 1                                    # the trigger outputs: +1.62 ns on HD
    if s["lat"] and s["sig"] != "SGN_I":
        return 2                                    # window comparators and the answer leg's inputs: +0.46 ns on HD
    if s["lat"]:
        return 3                                    # the sign of I, used for bit streams
    if s["clock"] and s["kind"] == "lvds":
        return 4                                    # REF_CLK: a GC pair on HP saves an HD pair and its resistor
    return 5                                        # the rest: slow, all fine on HD


# Plans. Each site: its HP bank, its preferred HD bank, and what the plan leaves unwired at that site.
# Carrier-wide: signals moved to the module's 1.8 V MIO pins (PS GPIO), and signals shared by all three sites.
OPTION = {s["sig"] for s in signals() if s["grp"] == P.OPTION}            # IN4-IN6, OUT4-OUT5 (D+2's extras)
IO = {s["sig"] for s in signals() if s["sig"].startswith(("IN", "OUT"))}  # every input and output jack
MIO = {"TX_ENABLE", "LOOP_HOLD"}
SHARED = {"SPI_SCLK", "SPI_MOSI"}
PLANS = {
    "full": dict(doc="three complete D+2 cards, nothing moved (for reference)",
                 sites={"W": ("HPA", "HDA", set()), "E": ("HPB", "HDB", set()), "N": ("HPC", "HDC", set())},
                 mio=set(), shared=set()),
    "full+carrier": dict(doc="three complete cards; TX_ENABLE and LOOP_HOLD on MIO; SCLK and MOSI shared",
                         sites={"W": ("HPA", "HDA", set()), "E": ("HPB", "HDB", set()), "N": ("HPC", "HDC", set())},
                         mio=MIO, shared=SHARED),
    "A": dict(doc="two complete D+2 sites (E, N); W carries the radio only (no input or output jacks wired)",
              sites={"W": ("HPA", "HDA", IO), "E": ("HPB", "HDB", set()), "N": ("HPC", "HDC", set())},
              mio=MIO, shared=SHARED),
    "B": dict(doc="three sites with ZCU102 J4's set (no IN4-IN6, OUT4, OUT5 anywhere)",
              sites={"W": ("HPA", "HDA", OPTION), "E": ("HPB", "HDB", OPTION), "N": ("HPC", "HDC", OPTION)},
              mio=MIO, shared=SHARED),
    "B2": dict(doc="E and N with J4's set and W with J4's set less IN2 and IN3",
               sites={"W": ("HPA", "HDA", OPTION | {"IN2", "IN3"}), "E": ("HPB", "HDB", OPTION),
                      "N": ("HPC", "HDC", OPTION)},
               mio=MIO, shared=SHARED),
}


def run(name, plan, verbose=True):
    sig = signals()
    hp_left = {b: 2 * n for b, (_, n) in HP.items()}          # pins
    hd_left = {b: n for b, (_, n) in HD.items()}
    hdgc_left = {b: HDGC_PER_BANK for b in HD}
    placed, penalties, problems = [], [], []
    mio_used = 0
    shared_done = set()
    for site, (hpb, hdb, omit) in plan["sites"].items():
        mine = [s for s in sig if s["sig"] not in omit]
        mine.sort(key=hp_rank)
        for s in mine:
            n = 2 if s["kind"] == "lvds" else 1
            if s["sig"] in plan["mio"]:
                mio_used += 1
                placed.append((site, s["sig"], "MIO"))
                continue
            if s["sig"] in plan["shared"]:
                if s["sig"] in shared_done:
                    placed.append((site, s["sig"], "shared"))
                    continue
                shared_done.add(s["sig"])
            if hp_rank(s) <= 4 and hp_left[hpb] >= n:
                hp_left[hpb] -= n
                placed.append((site, s["sig"], hpb))
                continue
            if s["kind"] == "lvds" and s["dir"] == "out":
                problems.append("%s %s: an LVDS output with no HP pair left in %s" % (site, s["sig"], hpb))
                continue
            order = [hdb] + sorted((b for b in HD if b != hdb), key=lambda b: -hd_left[b])
            bank = next((b for b in order if hd_left[b] >= n and (not s["clock"] or hdgc_left[b] >= n)), None)
            if bank is None:
                problems.append("%s %s: no HD pin left" % (site, s["sig"]))
                continue
            hd_left[bank] -= n
            if s["clock"]:
                hdgc_left[bank] -= n
            placed.append((site, s["sig"], bank))
            if s["lat"]:
                penalties.append((site, s["sig"], bank, HD_COST[(s["kind"], s["dir"])]))
    hp_used = {b: 2 * HP[b][1] - hp_left[b] for b in HP}
    hd_used = {b: HD[b][1] - hd_left[b] for b in HD}
    short = sum(1 for p in problems)
    if verbose:
        print("\n== %s: %s" % (name, plan["doc"]))
        print("   HP pins used: " + ", ".join("%s %d/%d" % (b, hp_used[b], 2 * HP[b][1]) for b in HP)
              + "   HD: " + ", ".join("%s %d/%d" % (b, hd_used[b], HD[b][1]) for b in HD)
              + "   MIO: %d" % mio_used)
        if penalties:
            per = collections.defaultdict(list)
            for site, s, bank, c in penalties:
                per[site].append("%s +%.2f" % (s, c))
            for site, items in per.items():
                print("   site %s, latency signals on HD (ns): %s" % (site, ", ".join(items)))
        else:
            print("   every latency-path signal on HP")
        for site, (_, _, omit) in plan["sites"].items():
            if omit:
                print("   site %s leaves out: %s" % (site, " ".join(sorted(omit))))
        if problems:
            print("   DOES NOT FIT, %d signals with no pin, first: %s" % (short, "; ".join(problems[:4])))
        else:
            print("   fits; spare: HP %d pins, HD %d pins" % (sum(hp_left.values()), sum(hd_left.values())))
    return not problems, placed


def main():
    names = sys.argv[1:] or list(PLANS)
    ok_all = True
    total = len(signals())
    print("card: %d FMC signals, %d pins (CARD_REPO %s)" % (total, sum(2 if s["kind"] == "lvds" else 1
                                                                      for s in signals()),
                                                           os.path.relpath(CARD_REPO, HERE)))
    for n in names:
        ok, _ = run(n, PLANS[n])
        ok_all &= ok
    sys.exit(0 if ok_all or not sys.argv[1:] else 1)


if __name__ == "__main__":
    main()
