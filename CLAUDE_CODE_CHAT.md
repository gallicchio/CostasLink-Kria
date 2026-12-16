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
