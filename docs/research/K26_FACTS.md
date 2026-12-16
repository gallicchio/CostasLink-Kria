# Facts for the carrier: the K26 module, its I/O banks, AMD's carriers, the FMC carrier side

Gathered 2026-12-15 by a research agent (Prompt 87) from AMD's documents, read through docs.amd.com; checked and
used by `tools/pin_budget.py` and PLAN.md. Every fact carries its source. **UNVERIFIED** marks what no primary
source confirmed. The documents were read at these revisions:

| Document | What it is | Revision read |
|---|---|---|
| DS987 | Kria K26 SOM data sheet | v1.6, 2026-03-25 |
| UG1091 | Kria K26 SOM carrier card design guide | v1.7, 2026-07-28 |
| UG1089 | KV260 starter kit user guide | v1.4, 2025-06-25 |
| UG1092 | KR260 robotics starter kit user guide | v1.1, 2024-04-24 |
| DS986, DS988 | KV260, KR260 data sheets | v1.3, v1.1 |
| UG1090 | Kria SOM thermal design guide | v1.0, 2021-11-19 |
| DS925 | Zynq UltraScale+ MPSoC DC and AC switching characteristics | v1.30, 2026-07-09 |
| UG571 | UltraScale architecture SelectIO resources | v1.16, 2025-01-14 |
| UG1182 | ZCU102 user guide | v1.7, 2023-02-21 |

Web pages: `https://docs.amd.com/r/en-US/<document>/<section name>`. Behind AMD's licence form, not read: the KV260
and KR260 schematics and BOMs (XTP682, XTP713, XTP743), the schematic checklist (XTP748), the official SOM trace
delays (XTP688) and the connector overlay drawing (XTP785).

## 1. The module

### 1.1 Connectors and mounting

| Item | Fact | Source |
|---|---|---|
| connectors | two, SOM240_1 and SOM240_2: Samtec AcceleRate HD, 0.635 mm pitch, 4 rows x 60 | DS987 "SOM Connector Overview" |
| on the module | ADF6-60-03.5-L-4-2-A (ASP-246101-01) | UG1091 "SOM Connector Overview"; DS987 dimension figure |
| **on the carrier** | **ADM6-60-01.5-L-4-2-A** (ASP-246100-01); Samtec also names REF-226081 and ASP-246100-02 | the same. DS987 v1.6 prints the suffix "-4-0-A"; UG1091, the DS987 drawing and Antmicro's board all use "-4-2-A" |
| stack | 5 mm standoff (UG1091 "Standoff Press-fit Process"); the lead codes 03.5 + 01.5 add to the same | UG1091 |
| standoffs | Samtec JSOM-0515-01, press-fit at 350 +/- 10 lb; Antmicro's open carrier uses Wurth 9774050960R 5 mm SMT spacers | UG1091 "Board to Board Assembly Guidelines"; Antmicro's KiCad board |
| placement | connectors 66.612 +/- 0.04 mm centre to centre; pads round 0.356 +/- 0.05 mm, non-solder-mask-defined; stencil 14 mil round apertures in 5 mil; fabrication plus assembly within +/- 40 um | UG1091 "Distance Tolerance Control", "Footprint Details", "Stencil Design" |
| module | 77 x 60 mm, 10.9 mm tall without cooling, 58 g; four 3.20 mm holes on 70.65 x 53.65 mm; heat spreader with four M3 holes on 61.00 x 28.5 mm | DS987 "K26 SOM Mechanical Dimensions" |
| carrier footprint | four 4.45 mm holes on 70.65 x 53.65 mm; SOM240_1 pin 1 8.09 mm above the lower hole and 3.77 mm in from it; pad span 63.11 mm | UG1091 figure "SOM240 Connector Pad Requirements" |
| **keep-out** | the whole 77 x 60 mm area (3.17 mm corner radius): **parts at most 1.0 mm tall** | UG1091 figure "K26 Keep Out Requirements" |
| cooler | the starter kits' active fan-sink: module plus cooler 60 x 77 x 27 mm; fan from 12 V on carrier connector J13, switched by `fan_en_b` (HDA20, LVCMOS33), driven by Linux as pwm-fan from TTC0 at 40 us. Rated 15 W. Its part number is not published | DS986, DS988 "Thermal"; AMD `kria-vitis-platforms` default.xdc; `zynqmp-sm-k26-revA.dts` |
| heat-spreader limit | 70 C (C grade), 85 C (I grade); rise = 1.0437 x P x R_SA | UG1090 |

### 1.2 PL I/O on the connectors

DS987 "Functional Interfaces" Table 1, "HPIO", "HDIO", and the SOM240_1 and SOM240_2 signal tables.

| K26 name | FPGA bank | kind | connector | brought out | global-clock pins |
|---|---|---|---|---|---|
| HPA | 66 | HP | SOM240_1 | 16 pairs: HPA00-14 and HPA_CLK0 | HPA_CLK0, HPA09, HPA10_CC, HPA11 |
| HPB | 65 | HP | SOM240_2 | 21 pairs: HPB00-19 and HPB_CLK0 (HPB19 is the PL PCIe block's PERSTN if that block is used) | HPB_CLK0, HPB09, HPB10_CC, HPB11 |
| HPC | 64 | HP | SOM240_2 | 21 pairs: HPC00-19 and HPC_CLK0 | HPC_CLK0, HPC09, HPC10_CC, HPC11 |
| HDA | 45 | HD | SOM240_1 | 21 pins (HDA00-20) | 8 HDGC: 00_CC, 01, 08_CC, 09, 12, 13, 16_CC, 17 |
| HDB | 43 | HD | SOM240_2 | 24 pins (HDB00-23) | the same 8 positions |
| HDC | 44 | HD | SOM240_2 | 24 pins (HDC00-23) | the same 8 positions |

116 HP pins (58 pairs) and 69 HD pins. DS987's "HPIO Bank Connections" table names only HPx_CLK0 as clock-capable;
its per-pin tables mark four GC pairs per HP bank. HP pins are routed on the module as differential pairs ("2.5
Gb/s"); HD pins as single-ended 50 ohm traces ("250 Mb/s") (DS987; UG1091 "HDIO Signals", "HPIO Signals"). DCI
(240 ohm VRP on the module) only on the HP banks.

**Trace delays on the module** (AMD's public Vivado board file `XilinxBoardStore/boards/Xilinx/k26c/1.4/part0_pins.xml`,
`pcb_min/max_delay` per SOM240 pin): HPA 0.36-0.48 ns, HPB 0.41-0.63 ns, HPC 0.32-0.52 ns, HD 0.34-0.55 ns.

**UNVERIFIED: which HD pins form true P/N pairs** for LVDS_25 inputs. The package file for the module's device
(xck26-sfvc784) or Vivado's pin report settles it; UG1091 routes HD pins uncoupled.

### 1.3 Bank supplies (VCCO)

DS987 "SOM Connector Power Pins" Table 1, "MIO Banks", "Absolute Maximum".

- **The carrier supplies all six PL VCCOs**, at most 1.0 A each: HPA, HPB, HPC 1.00-1.80 V; HDA, HDB, HDC 1.20-3.30 V.
  Tolerance at the connector +3 % / -2 % (1.764-1.854 V for 1.8 V). Absolute maximum 2.0 V on HP, 3.4 V on HD.
- An unused bank's VCCO pins are tied together, to ground or to a valid VCCO.
- **MIO banks 500, 501, 502 are fixed at 1.8 V**, supplied by the module.
- The starter kits run HDA at 3.3 V (the fan line, the KR260's SFP sideband lines).

### 1.4 The PS side

- **MIO bank 501: 23 pins on the connector**: MIO26-31 and MIO35-51 (MIO32-34 reserved; MIO34 is the PS power-down).
  MIO31 is PMU_GPI (shutdown request), MIO35 PMU_GPO (watchdog or reset), MIO36/37 Linux's default UART1.
- **MIO bank 502: 26 pins** (MIO52-77).
- From bank 500: I2C1 on MIO24/25 at 1.8 V; MIO12 is FWUEN.
- MIO at most 250 Mb/s. One SD controller and one SPI port (three selects) are free for the carrier.
- **I2C addresses taken on the module:** 0x50/0x58 (its EEPROM), 0x30/0x31 (DA9062), 0x32 (DA9130), 0x33 (DA9131),
  0x68 (PL power monitor), 0x70 (PS power monitor). **The carrier's FRU EEPROM is expected at 0x51** (ST M24C64,
  which also answers at 0x59); AMD's Linux device tree for the module marks it "required by spec".
- **PS-GTR: four lanes, 6 Gb/s**, GTR_REFCLK0-3 (AC-coupled on the module, 0.01 uF; no coupling capacitors on the
  data lanes). PCIe Gen1/2 (x1, x2, x4), SATA 3.1, USB 3.0, DisplayPort 1.2, SGMII. Route at 90 ohm differential,
  at most two vias, stubs under 50 mil (UG1091 "PS-GTR Transceivers").

| PS-GTR lane | KV260 | KR260 |
|---|---|---|
| 0 | DisplayPort (second lane), refclk 0 = 27 MHz | SGMII (GEM0), refclk 0 = 125 MHz |
| 1 | DisplayPort, refclk 0 | DisplayPort (single lane), refclk 1 = 27 MHz |
| 2 | USB0 3.0, refclk 1 = 26 MHz | USB0 3.0, refclk 2 = 26 MHz |
| 3 | unused | USB1 3.0, refclk 2 |

(AMD's mainline Linux overlays `zynqmp-sck-kv-g-revB.dtso`, `zynqmp-sck-kr-g-revB.dtso`.) **UNVERIFIED:** which
protocol each lane may carry and the reference frequencies allowed (UG1085, not read).

### 1.5 The PL transceivers

- **GTH quad 224, four lanes, all on SOM240_2**; GTH_REFCLK0 and 1 AC-coupled on the module; the carrier supplies
  the reference clocks (DS987 "GTH Transceivers"). Route at 90 ohm differential, stubs under 24 mil (UG1091).
- **Line rate:** K26C 12.5 Gb/s (-2LE at 0.72 V; DS925 GTH Table 1); K26I 10.3125 Gb/s (DS987 Table 4).
- **Reference clock 60-820 MHz** (DS925 GTH Table 3): a 10 MHz station reference cannot drive it directly.
- The KR260's SFP+ cage is on GTH lane 2 with GTH_REFCLK0 at 156.25 MHz from oscillator U90 (FPGA Ninja's `taxi`
  KR260 `sfp.xdc`, third party; AMD's KR260 device tree names "u90 - SFP+ 156.25 MHz").

### 1.6 Power and sequencing

DS987 "SOM Connector Power Pins", "Power Sequencing"; UG1091 "Power Sequencing", "SOM Power Integrity"; UG1090.

- **VCC_SOM 5 V (4.75-5.25 V), at most 50 mV peak to peak**; the connectors carry 4 A, the module draws at most 3 A.
  AMD recommends a current monitor on it (its kits: INA260 at 0x40).
- VCC_BATT 1.2-1.5 V (150-3650 nA), or ground with no battery.
- **Sequence:** 5 V stable; the carrier releases PWROFF_C2M_L (pulled up to 5 V on the module); within 50 ms the
  module raises VCCOEN_PS_M2C and the carrier enables its PS-peripheral supplies; PWRGD_FPD/LPD_M2C rise about 50 ms
  after release; PS_POR_L is released 10 ms later. In parallel VCCOEN_PL_M2C rises within 55 ms: **only then may
  the carrier turn on the HP and HD VCCOs**; PWRGD_PL_M2C follows. These module outputs are 5 V push-pull with a
  49.9 kOhm pull-down.
- **Power-down:** the carrier turns the VCCOs off when the VCCOEN lines drop, and **waits more than 2 s** before
  releasing PWROFF_C2M_L again, or the sequencer can lock up until all power is removed.
- Load: PL VCCINT 0.72 V up to 6.5 A (50 % step); VCU 0.9 V 3.5 A; PS 0.85 V 3.5 A.
- **Power:** 9.7 W worst case at Tj 85 C in UG1090's power-estimator example; the kits' coolers are rated 15 W.

### 1.7 Straps, reset, JTAG

DS987 "Sideband Signals", "Boot Sources"; UG1091 "SOM Configuration and Control Signals"; UG1089 "Interfaces".

- JTAG (TCK, TMS, TDI, TDO) at 1.8 V on SOM240_1 A22-A25, 4.7 kOhm pull-ups on the module. AMD recommends bringing
  it out on every carrier.
- MODE0-3 pulled up on the module: open for 1, 0 ohm to ground for 0. QSPI32 = 0010, eMMC = 0110. The KV260 rev 2
  has jumper J20 for JTAG boot.
- PS_POR_L (4.7 kOhm pull-up; the carrier may hold it low); PS_SRST_C2M_L for debug; PWROFF_C2M_L; MIO12_FWUEN_C2M_L
  (firmware-update button); PS_ERROR_OUT and PS_ERROR_STATUS at 1.8 V.
- The 33.33 MHz PS reference and the 32.768 kHz RTC crystal are on the module.
- The kits hold PS_POR_L until the carrier's own power-good, and the carrier's I/O resets until 25 ms after the PS
  and PL domains are good (DS986/DS988 "Power and Electrical").

## 2. HD banks against HP banks (UltraScale+)

UG571 v1.16 chapter 3 (pp. 339-345, Tables 3-1 and 3-2); DS925 v1.30.

- **HD banks receive LVDS at VCCO = 1.8 V**: LVDS_25, SUB_LVDS, SLVS_400_25 and LVPECL inputs. UG571 Table 3-2 note 3:
  "no specific requirement on the VCCO ... on LVDS_25 inputs provided the VCCO level is high enough"; DS925 "LVDS DC
  Specifications (LVDS_25)": inputs "without internal termination have no VCCO requirements"; common mode 0.300-1.425
  V, differential 100-600 mV; input range -0.2 V to VCCO + 0.2 V.
- **No internal termination on HD** (DIFF_TERM unsupported): an external 100 ohm resistor per pair.
- **No true differential output on HD** (no LVDS or SUB_LVDS output; UG571 Table 3-1 note 1). Pseudo-differential
  DIFF_SSTL18_I and DIFF_HSTL_I_18 exist.
- **No IDELAY/ODELAY, ISERDES/OSERDES on HD**; IDDRE1 and ODDRE1 exist.
- **Speed on HD:** single-ended 250 Mb/s DDR, 125 Mb/s at 4 mA (UG571 Table 3-2 notes 1-2); LVDS receive 250 Mb/s
  DDR, 125 Mb/s SDR (DS925 "PL Performance" Table 1). HP LVDS at -2 / 0.72 V: 1250 Mb/s component mode, 1400 native.
- **Buffer delays** (DS925 "IOB HD Switching Characteristics" and "IOB HP Switching Characteristics",
  TINBUF_DELAY_PAD_I and TOUTBUF_DELAY_O_PAD, the K26's -2 at VCCINT 0.72 V column), ns:

| standard | HP in | HD in | HD costs (in) | HP out | HD out | HD costs (out) |
|---|---|---|---|---|---|---|
| LVDS (HP) / LVDS_25 (HD) | 0.539 | 1.003 | **+0.46** | 0.626 | none | - |
| LVCMOS18, FAST, 12 mA | 0.418 | 0.915 | **+0.50** | 0.573 | 2.197 | **+1.62** |
| DIFF_SSTL18_I, FAST | 0.316 | 0.961 | +0.65 | 0.454 | 2.001 | +1.55 |

HD output delays are larger at 0.72 V than at 0.85 V (2.197 against 1.805 ns); HP delays are the same at both.

## 3. AMD's KV260 and KR260

Part numbers from AMD's Linux device trees, DS986/DS988, UG1089/UG1092, AMD's XDCs and one third-party XDC.

| function | KV260 | KR260 |
|---|---|---|
| Ethernet | 1 port: GEM3 RGMII on MIO64-75, TI DP83867 | 4: GEM0 SGMII on PS-GTR lane 0 and GEM1 RGMII on MIO38-49 (DP83867); two PL RGMII ports on HPA and HPB (DP83867CSRGZ) |
| USB 2.0 ULPI | USB0 on MIO52-63 | USB0 on MIO52-63, USB1 on MIO64-75. PHY part **UNVERIFIED** |
| USB 3.0 hub | one Microchip USB5744 (I2C 0x2d) on USB0, 4 ports | two USB5744 behind a PCA9546 mux (0x74), 2 x 2 ports |
| port power | 900 mA a port, 2.1 A in all | 1 A switch per pair, 2.0 A in all |
| USB-UART/JTAG | FTDI device on J4; JTAG header J3 (FTDI part **UNVERIFIED**) | the same |
| microSD | SD1 on MIO bank 501, 4-bit, no UHS-I | through a USB-to-SD bridge |
| power in | 12 V 3 A barrel J12 (5.5/2.5 mm) | the same |
| 5 V for the module | "on-board regulator", 3 A (part **UNVERIFIED**) | the same |
| power monitor | TI INA260 at 0x40 on the module's 5 V | the same |
| clocks | Si5332 (u17): 125, 25, 48, 24, 26, 27 MHz | Si5332 (0x6a) and fixed oscillators: 125, 27, 26, 156.25 (SFP+), 2 x 25, 74.25 MHz |
| reset and GPIO | - | Dialog SLG7XL45106 (0x11) |
| SFP+ | - | GTH lane 2, GTH_REFCLK0 156.25 MHz; sideband on HDA/HDB at 3.3 V; 3.3 V 600 mA |
| PCIe or M.2 | none | none |
| DisplayPort | DP 1.2a on PS-GTR 0 and 1; HDMI through an STDP4320 | DP on lane 1 |
| fan | J13, 12 V; `fan_en_b` on HDA20 | the same |
| Pmod, Raspberry Pi | one Pmod; RPi camera connector | four Pmods; a 40-pin HAT header |

AMD's `kr260_pmod_gps` platform takes its pulse per second on HDA18 at LVCMOS33.

**Antmicro's Kria K26 devboard** (open hardware, Apache-2.0, KiCad: github.com/antmicro/kria-k26-devboard; parts
read from its schematics): 6-15 V jack, USB-C PD or PoE in; LTC4358 ideal-diode ORing; RT6236A buck for the module's
5 V (remote sense); AP62301 bucks; USB3310C ULPI PHY; USB7016 hub; FT4232HPQ with a 93LC66B EEPROM; DP83867CR; microSD
with UHS-I through an NVT4858 and a TPS2116; NB3L202K clock buffer; M.2 key E; TPS3840 supervisors;
ADM6-60-01.5-L-4-2-A-TR connectors measured 66.60 mm apart.

## 4. The FMC carrier side

VITA 57.1 is sold by VITA; the facts here are from the CostasLink-FMC repository's `docs/research/FMC_FACTS.md`
(its notes of the public 2008 text), Samtec's drawings and UG1182.

- **Carrier connectors:** LPC ASP-134603-01 (rev P; SEAF-40-06.5-10-A with rows C, D, G, H filled); HPC
  ASP-134486-01 (rev S; the ZCU102's J5 and J4, UG1182 Table 2-1). Module: LPC ASP-134604-01, HPC ASP-134488-01.
  6.5 + 3.5 mm: the 10 mm stack. **An HPC carrier socket takes an LPC module** (vita.com FMC FAQ).
- **Rails a site gives:** 12P0V 1 A (2 pins), 3P3V 3 A (4 pins), 3P3VAUX 20 mA, VADJ 2 A on LPC (G39, H40) or 4 A
  on HPC; each 5 %. A module may hold 1000 uF on 12P0V, 3P3V and VADJ, 150 uF on 3P3VAUX, and dissipate 10 W.
- **Management:** PG_C2M (D1), the carrier's power good; PG_M2C (F1, HPC only); PRSNT_M2C_L (H2), grounded on the
  module; GA0/GA1 (C34/D35) from the carrier set the module EEPROM's address (0x50-0x53); SCL/SDA (C30/C31) to the
  module's EEPROM on 3P3VAUX.
- **The ZCU102** (UG1182 pp. 41, 95, 106): one VADJ for both sites (1.2, 1.5 or 1.8 V), set by its controller from
  the cards' EEPROMs, **0 V when no valid record is found**; PRSNT switches a card into the JTAG chain, so a card
  joins TDI to TDO.
- **Mechanics:** module 76.5 x 69 mm (single width; double 139 mm); parts up to 4.7 mm under the module at the 10 mm
  stack (FMC_FACTS.md section 4). **UNVERIFIED:** VITA's carrier keep-outs and standoff positions, and the pitch
  between adjacent sites (69 + 70 = 139 is only an inference).

## 5. Not confirmed, and where it would be

- FTDI part, ULPI PHY, the 12 V to 5 V regulator, the fan-sink and the KR260's USB-SD bridge: XTP682/XTP713/XTP743
  and the KR260 BOM (AMD account and licence form).
- HD P/N pairing and whether Vivado accepts LVDS_25 in an HD bank at 1.8 V: the package file or a Vivado pin report.
- PS-GTR protocol per lane and reference frequencies: UG1085.
- VITA 57.1-2010/2019 carrier keep-outs: the standard itself.
- The official trace delays (XTP688) and the connector overlay (XTP785).
