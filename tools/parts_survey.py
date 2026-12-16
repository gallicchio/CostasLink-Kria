#!/usr/bin/env python3
"""The carrier's parts survey: JLCPCB's stock of every candidate, before the plan names a part (CLAUDE_PCB.md 45).

Each row: the function, the candidate part numbers (prefixes, searched as keywords), and where the candidate comes
from. Matching by prefix also returns other makers' parts and unrelated parts, so read every row before believing
it. Re-run on the day of the order.

    python3 tools/parts_survey.py            prints a table; writes build/parts_survey.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "tools"))
import jlc_api as J                                      # noqa: E402

CANDIDATES = [
    ("K26 connector, carrier side", ["ADM6-60-01.5-L-4-2-A"], "UG1091"),
    ("FMC carrier connector, HPC", ["ASP-134486-01"], "UG1182; the card's FMC_FACTS"),
    ("FMC carrier connector, LPC", ["ASP-134603-01"], "the card's FMC_FACTS"),
    ("Ethernet PHY, RGMII", ["DP83867IR", "DP83867CR", "DP83867E"], "KV260, KR260, Antmicro"),
    ("USB 2.0 ULPI PHY", ["USB3320C", "USB3310C"], "Antmicro (USB3310C)"),
    ("USB 3 hub", ["USB5744", "USB7206", "USB7016"], "KV260 (USB5744), Antmicro (USB7016)"),
    ("USB to UART and JTAG", ["FT4232HQ", "FT4232HL", "FT2232HQ"], "Antmicro (FT4232HPQ)"),
    ("SD level translator", ["NVT4858", "TXS0206"], "Antmicro (NVT4858)"),
    ("I2C switch", ["TCA9548A", "PCA9548A"], "ZCU102 style"),
    ("I2C GPIO expander", ["TCA9555", "TCA6416A"], "the card uses TCA9555"),
    ("current monitor", ["INA260", "INA226", "INA238"], "AMD's kits (INA260)"),
    ("FRU EEPROM", ["M24C64", "24AA64", "AT24C64"], "K26 expects 0x51"),
    ("12 V eFuse, per site", ["TPS25947", "TPS259474", "TPS2663", "TPS1663"], "-"),
    ("clock synchronizer (locks to 10 MHz or 1 pps)", ["LMK05318", "LMK05028", "Si5345", "Si5341", "8A34001"], "-"),
    ("clock generator, fixed", ["Si5332", "LMK03328"], "KV260 (Si5332)"),
    ("fan controller", ["EMC2302", "EMC2301", "MAX31760"], "-"),
    ("SFP+ 20-pin connector and cage", ["1888247-1", "SFP cage", "2227302-1"], "1888247-1 is the connector, not the cage"),
    ("M.2 key M socket", ["MDT420M03001", "MDT420M"], "MDT420M03001 is the right-angle (flat) one"),
    ("microSD socket", ["TF-01A", "microSD push"], "-"),
    ("12 V input connector", ["Mini-Fit Jr 4P", "5566-04", "39-30-1040"], "-"),
    ("buck, 5 V for the module", ["TPS56637", "TPS568230", "RT6236"], "Antmicro (RT6236A)"),
    ("buck, 3.3 V and 1.8 V", ["TPS56A37", "TPS62A02", "AP62301"], "Antmicro (AP62301)"),
]


def best(keyword):
    lst, ts = J.search(keyword, page_size=30)
    rows = []
    for it in lst:
        model = it.get("componentModelEn") or ""
        rows.append(dict(code=it.get("componentCode"), model=model, brand=it.get("componentBrandEn"),
                         stock=it.get("stockCount") or 0, kind=it.get("componentLibraryType"),
                         price=(it.get("componentPrices") or [{}])[0].get("productPrice")))
    rows.sort(key=lambda r: -r["stock"])
    return rows, ts


def main():
    out = []
    for func, kws, src in CANDIDATES:
        print("\n%s  (%s)" % (func, src))
        for kw in kws:
            rows, ts = best(kw)
            hit = [r for r in rows if kw.split()[0].upper().replace("-", "") in (r["model"] or "").upper().replace("-", "")]
            shown = (hit or rows)[:3]
            if not shown:
                print("   %-22s nothing" % kw)
            for r in shown:
                print("   %-22s %-10s %-30s %-14s stock %6d  %s  $%s" % (kw, r["code"], r["model"][:30],
                      (r["brand"] or "")[:14], r["stock"], r["kind"], r["price"]))
            out.append(dict(function=func, keyword=kw, rows=shown, fetched=ts, matched=bool(hit)))
    os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "build", "parts_survey.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
