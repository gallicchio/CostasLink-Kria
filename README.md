# CostasLink-Kria

A carrier for an AMD Kria K26 module and three [CostasLink-FMC](https://github.com/gallicchio/CostasLink-FMC)
radio cards: one station of a quantum position verification experiment, with Ethernet, USB 3, an NVMe slot,
microSD, SFP+ and the station's 10 MHz and 1 pps, none of which takes an FPGA pin from the cards.

![floorplan](docs/img/floorplan.png)

| | |
|---|---|
| the plan | [PLAN.md](PLAN.md) |
| facts and sources | [docs/research/K26_FACTS.md](docs/research/K26_FACTS.md) |
| pins: three cards on the K26 | `python3 tools/pin_budget.py` |
| floorplan and its checks | `python3 gen/floorplan.py`, `python3 docs/figures.py` |
| JLCPCB stock of the candidates | `python3 tools/parts_survey.py` |
| the conversation | [CLAUDE_CODE_CHAT.md](CLAUDE_CODE_CHAT.md) |

The scripts read the card from the sibling directory `../CostasLink-FMC` (or `CARD_REPO`).

Designed by Jason Gallicchio with Claude (Anthropic's Claude Code, Opus 5.5), from December 2026.
Licence: CERN-OHL-P-2.0 for the hardware, MIT for the software ([LICENSE](LICENSE)).
