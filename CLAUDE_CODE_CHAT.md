# CostasLink-Kria: the conversation that designs it

Every prompt is logged here verbatim, with what was done about it. The board is the carrier for three
CostasLink-FMC cards (github.com/gallicchio/CostasLink-FMC), designed by Jason Gallicchio with Claude (Opus 5.5).
The work started inside the CostasLink-FMC session; its earlier prompts (1-86) are in that repository's
CLAUDE_CODE_CHAT.md.

## Prompt 87 (2026-12-15)

> In parallel, maybe with a sub-agent, start the design on the Kria base board. It should have at least 3 FMC sockets, ethernet, USB host for WFi and GPS and SSD, power, microSD, UART/JTAG, and sockets for the Kria K26 module. Maybe SFP cages for the transceivers. Maybe add anything else that would be useful from KV260 or KR260 or other eval boards -- things that wouldn't interfere with the primary dungeon of hosting 3 CostasLink-FMC cards.

("dungeon" read as "duty".)

What was done (2026-12-15, beside CostasLink-FMC's route d2r3):
- A research agent read DS987, UG1091, UG1089, UG1092, DS925, UG571 and UG1182; its facts, with sources, are
  `docs/research/K26_FACTS.md`.
- `gen/floorplan.py`: the cards on three sides of the module (west, north, east), every FMC connector beside it;
  232 x 180 mm; the card's geometry read from its repository. `docs/figures.py` draws it.
- `tools/pin_budget.py`: three complete cards need 213 PL pins against the K26's 185. Plan A (two complete sites,
  one radio-only site) and plan B (three sites with ZCU102 J4's set) fit; the choice is put to Jason (PLAN.md 5).
- `tools/parts_survey.py`: JLCPCB stock of every candidate; the module connector is not stocked.
- PLAN.md, README.md, docs/TO_FETCH.md.

## Prompt 88 (2026-12-16, while CostasLink-FMC's route d2r6 runs)

> For the Kria carrier, go with plan A (two sites fully wired, the third radio only). At least at first, keep the NVMe slot, second Ethernet port and a second SFP+ cage. The 2nd Ethernet and second SFP+ are lower priority, so drop them if they push this board to be much larger than it would otherwise need to be. My vision is that the 3 FMC connectors will be on 3 sides of the K26 module and almost everything else will be on the 4th side. If this doesn't make sense, I'm perfectly happy to move things around to make the board easier to route, smaller, or less expensive. In addition to the microSD card, there should be soldered-on flash (like QSPI) for longer-term reliability of modules that are up outside near the antennas? When it's up there, it might be nice to power it over PoE. How many of the CostasLink-FMC cards could be power and run over a single PoE? This PoE would be the one connected to the PS, and I don't know how much that changes things. Also, I'd prefer USB-C for the FTDI JTAG/UART if that's possible. (Would you use a FT4232HPQ like other boards?) It would be nice if the M.2 slot could accept either an SSD or a WiFi card.

## Prompt 90 (2026-12-16, sent while Prompt 88 was being worked on)

> There is no need to go with the particular FTDI that I suggested. Use whatever would work best and is best supported for JTAG and Debug.

(Prompt 89, sent between them, asked about CostasLink-FMC's router; it is in that repository's log.)

What was done (2026-12-16), recorded in PLAN.md:
- Plan A is the design (PLAN.md 5). The NVMe slot, the second Ethernet port and the second SFP+ cage stay: on the
  panel edge they fit in the 232 mm the cards already set, so the board does not grow for them.
- The floorplan already has the connectors on three sides of the module and the panel on the fourth. What stays off
  the panel (supplies, clocks) goes in the two north corners, which the rectangle has anyway.
- Soldered flash: a production K26 (K26C, K26I) carries 512 Mb QSPI and 16 GB eMMC on the module (DS987), so boot
  firmware in QSPI and the system on eMMC (AMD's QSPI-to-eMMC flow). The microSD becomes recovery. (The starter
  kits' module has no eMMC.) K26I for the stations near the antennas.
- PoE: an 802.3bt Type 4 (class 8) port gives 71.3 W at the carrier, about 65 W at 12 V: the station and three cards
  at their typical draw (about 56 W), not every load at its maximum at once. Type 3: two cards; PoE+: none. Which MAC
  the port serves changes nothing: the power comes off the jack's centre taps before the PHY.
- JTAG and UARTs: FT4232HL behind a USB-C receptacle (5.1 kOhm on each CC line, a USB 2.0 device). Vivado's
  program_ftdi supports the FT232H, FT2232H and FT4232H (UG908), not the FT4232HP; JLCPCB has 2,648 FT4232HL and no
  FT4232HPQ.
- M.2: an SSD (key M) and a Wi-Fi card (key E) do not fit one socket. A key M slot and a key E 2230 slot share the
  PS's one PCIe lane through a 2:1 PCIe switch (HD3SS3212), chosen from software at boot; the key E slot also gets a
  USB 2.0 port for the card's Bluetooth.

## Prompt 91 (2026-12-16)

> Great. Use the one that is most supported by AMD's tools.

The FT4232H (FT4232HL, LQFP-64): one of the three chips Vivado's program_ftdi writes (FT232H, FT2232H, FT4232H;
UG908), which makes channel A Vivado's JTAG cable and B-D UARTs, as on AMD's own boards. The FT4232HP (Antmicro's
choice) is not on that list.

## Prompt 92 (2026-12-16)

> Your plan sounds good. Go with 802.3bt Type 4 and the 12 V input are joined by ideal diodes. Can the small PCIe switch (HD3SS3212) be used to detect which (SSD or WiFi) is inserted? Is the boot software configuration only required in the case where both are plugged in? If both are plugged in, will anything break? Or are they arranged such that only one can plug in?

What was done (2026-12-16): PoE Type 4 with ideal-diode ORing recorded as decided (PLAN.md 8.1); the two slots'
detection and both-inserted behaviour written as PLAN.md 6.1, from congatec AN43 (M.2 pins) and TI SLASE74F
(HD3SS3212). The switch detects nothing; each slot's CLKREQ# is read at boot instead (to confirm in the M.2
specification); a U-Boot script sets the switch on every boot; both cards in breaks nothing.

## Prompt 93 (2026-12-16)

> Are any of the accessories stealing PL lines that could have been used to connect more SMAs on the FMC cards? Or are all of the accessory lines PS lines? For the FMC cards that are not fully connected in the new plan, what is missing? Just the SMA inputs and outputs? Could these lines be connected through some much slower path, so that they would still be usable for very IO rather than completely disabled?

## Prompt 94 (2026-12-16, sent while Prompt 93 was being worked on)

> Sorry, I meant "for very slow IO"

What was done (2026-12-16), PLAN.md 5.1:
- No accessory takes a PL I/O pin but the carrier's own 1 pps (one of plan A's two spare HD pins). Everything else
  is on MIO, PS-GTR or GTH pins, which cannot serve as PL I/O. (AMD's kits put the fan enable, SFP+ sideband and
  KR260's PL Ethernet on PL pins; this carrier does not.)
- Site W lacks exactly its seven input and six output jacks' lines (IN0-IN6, OUT0-OUT5); its radio is complete.
- The 1 pps reaches the FPGA through the E and N cards' IN2 jacks anyway, so the two spare HD pins go to W's IN0
  (an LVDS input at +0.46 ns) instead. The other twelve go through the PS's I2C: two LVDS quad receivers and a
  16-bit expander for the inputs, a second expander on W's VADJ for the outputs. Level signals at about a kilohertz
  from software; short pulses are missed.
- MIO was found over-subscribed by the M.2 slots' sideband; their CLKREQ# and PEWAKE# go to the input expander's
  spare lines.

## Prompt 116 (2026-12-20, in the CostasLink-FMC session, before a power outage)

> Yes, commit the lessons and start a GitHub repo for CostasLink-Kria just like the other pcbs

What was done: github.com/gallicchio/CostasLink-Kria was created public, like CostasLink-FMC and CostasLink-PYNQ-Z2,
with the same licence (CERN-OHL-P-2.0 and MIT). Its history was checked before the first push: there were no
vendor documents (`datasheets/` is ignored), no private details, and no home-directory paths. The design stands
where Prompts 93-94 left it: start at PLAN.md.
