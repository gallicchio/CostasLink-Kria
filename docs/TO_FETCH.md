# What only a person can fetch

| what | why | where |
|---|---|---|
| KV260 schematic and BOM (XTP682, XTP713), KR260 schematic and BOM (XTP743), schematic checklist (XTP748) | the parts AMD used for the 5 V regulator, the ULPI PHY, the FTDI and the SD path; their power sequencing circuit | docs.amd.com, behind AMD's account and licence form |
| K26 trace delays (XTP688) and connector overlay drawing (XTP785) | the latency of each SOM pin; the footprint drawing | the same |
| the package file for xck26-sfvc784 (or XCZU5EV-SFVC784) | which HD pins are true P/N pairs for LVDS inputs | AMD's package pinout files, or a Vivado pin report |
| UG1085 (Zynq UltraScale+ TRM) | which protocol each PS-GTR lane may carry; the MIO groups of SD1 and GEM3 | docs.amd.com (public) |
| VITA 57.1-2019 | the carrier's keep-outs and standoff positions | VITA (sold) |
| two ADM6-60-01.5-L-4-2-A per board | JLCPCB had none in stock on 2026-12-15 | Samtec, Digi-Key, Mouser; or JLCPCB global sourcing |
| a K26 module and a fan-sink rated 15 W | AMD does not sell the starter kits' cooler alone | AMD distributors; third-party Kria coolers |
| a photo of a CostasLink-FMC card beside a ruler, from the side | the parts under the card at the 10 mm stack, for the baseplate's posts | the bench |
