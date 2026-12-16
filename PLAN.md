# CostasLink-Kria: the plan

A carrier for one AMD Kria K26 module and three CostasLink-FMC radio cards: one station of a quantum position
verification experiment, with its own network, storage and timing. The card is
github.com/gallicchio/CostasLink-FMC (the sibling directory `../CostasLink-FMC`); everything the carrier needs from
the card is read from that repository by the scripts here, never copied.

Facts and their sources: `docs/research/K26_FACTS.md`. Stock: `tools/parts_survey.py` (JLCPCB, 2026-12-15).

## 1. What is asked (Prompt 87, Jason's words in the prompt log)

| asked | how |
|---|---|
| at least 3 FMC sockets | three LPC sites around the module (section 3) |
| sockets for the K26 | the two Samtec AcceleRate HD connectors and their standoffs (section 9) |
| Ethernet | one gigabit port on the PS (RGMII); a second on SGMII if wanted (section 6) |
| USB host for Wi-Fi, GPS and SSD | a four-port USB 3 hub on the PS (section 6) |
| power | 12 V in; the module's 5 V, the cards' 12 V switched and measured per site (section 8) |
| microSD | the PS's SD controller (section 6) |
| UART/JTAG | one USB-C port: JTAG and three UARTs; the standard 14-pin JTAG header too (section 6) |
| maybe SFP cages | two SFP+ on the PL's transceivers, clocked from the station's reference (section 7) |
| useful extras that do not get in the cards' way | none takes a PL pin: an M.2 NVMe slot, the station's 10 MHz and 1 pps in and fanned out to the cards, a fan controller, current monitors, one switch for every LED (sections 6-8) |

Prompt 88 (2026-12-16) decided and added:

| asked | how |
|---|---|
| plan A | two complete sites (E, N) and a radio-only site (W) (section 5) |
| keep the NVMe slot, the second Ethernet port and the second SFP+ cage, unless the last two make the board much larger | all three kept: on the panel edge they fit in the width the cards already set (section 3) |
| the FMC connectors on three sides of the module, almost everything else on the fourth | as the floorplan has it; the north corners, which the rectangle has anyway, take what needs no panel (section 3) |
| soldered flash for the stations by the antennas | on the module: a production K26 carries 512 Mb QSPI and 16 GB eMMC (section 6) |
| PoE on the PS's port; how many cards it runs | 802.3bt Type 4: the station and three cards at their typical draw (section 8) |
| USB-C for JTAG and the UARTs; any FTDI part that is best supported (Prompt 90) | FT4232HL behind a USB-C receptacle (section 6) |
| an M.2 slot for an SSD or a Wi-Fi card | a key M slot and a key E slot sharing the one PCIe lane through a switch (section 6) |

## 2. What the card needs from a carrier

From the card's repository (`gen/fmc_pins.py`, `PLAN.md` 3.1 and 3.8, `gen/floorplan.py`):

- **46 signals on 71 FPGA pins**: 25 LVDS pairs (8 to the card: the transmit drive; 17 from it: 9 window
  comparators and sign, 7 single-threshold inputs, the reference clock) and 21 single-ended lines at VADJ (4 fast
  trigger outputs, 2 slow outputs, the ADC's 8 bits and its clock, the serial bus and 3 control lines).
- **Two latency legs, each in one FPGA bank**: the challenge leg (comparators in, triggers out) and the answer leg
  (two detector inputs in, the transmit pairs out).
- **VADJ 1.8 V** (the K26's HP banks stop at 1.8 V); **12 V at 974 mA typical, 1.12 A at most** (a fully used card
  is over the FMC's 1 A: here each site gets its own limit above that); 3P3VAUX for its EEPROM; it does not use 3P3V.
- **168 x 68.5 mm**: 76.5 mm over the carrier, 91.5 mm overhanging, with three mounting holes in the overhang and
  SMA jacks that need 16 mm round each for a torque wrench.

## 3. Floorplan

![floorplan](docs/img/floorplan.png)

`gen/floorplan.py` (checks: cards clear of each other and of the module, jacks on different cards at least 16 mm
apart; the nearest pair is 89 mm). The carrier is **232 x 180 mm** (a ZCU102 is about 229 x 267).

- **The cards face west, north and east, and every FMC connector stands beside the module.** The module lies with its
  long side east-west, so its two connectors (66.6 mm apart) face the west and east sites' connectors 15 mm away;
  the north site sits against the module's north edge, shifted toward the connector that serves it.
- **Why:** in a row of three, the outer sites' connectors would be about 60 mm from the module's, 45 mm more than
  here: about 0.3 ns each way at 6.1-7.1 ps/mm, 0.6 ns on a path in and out.
- **The panel** is the south edge, under no card and 232 mm long: both RJ45s (the PS's with PoE), both SFP+
  cages, four USB 3 ports, the USB-C debug port, the microSD, the 12 V input, the 10 MHz and 1 pps inputs. About
  150 mm of connectors, so the second Ethernet port and the second SFP+ cage do not widen the board. The two north
  corners (76.5 x 66.5 mm each, outside every card's shadow) take what needs no panel: the supplies and the clocks.
- **PoE's front end stays beside its RJ45:** the 48 V side is isolated from the board's ground (1500 V), so it
  cannot run across the planes. If the panel strip (36 mm deep, `PANEL` in `gen/floorplan.py`) cannot hold the jack, the PD controller and
  its transformer, the board grows about 10 mm south.
- Under each card's 76.5 mm over the carrier, parts up to 4.7 mm (VITA 57.1); under the module, 1.0 mm (UG1091).

## 4. Which bank serves which site

| site | HP bank | module connector | HD bank first |
|---|---|---|---|
| W | HPA (bank 66, 16 pairs) | SOM240_1 | HDA (21 pins) |
| E | HPB (bank 65, 21 pairs) | SOM240_2 | HDB (24 pins) |
| N | HPC (bank 64, 21 pairs) | SOM240_2 | HDC (24 pins) |

HPC's traces on the module are the shortest (0.32-0.52 ns), so it serves the site whose carrier traces are longest.
Every PL bank runs at 1.8 V, the cards' VADJ.

## 5. Three cards on 185 pins: plan A (decided by Jason, Prompt 88)

**Three complete cards need 213 PL pins; the K26 has 185.** `tools/pin_budget.py` fills each site's HP bank in
latency order (transmit pairs, then trigger outputs, then latency inputs) and puts the rest on HD pins, where an
LVDS input costs +0.46 ns and a 1.8 V output +1.62 ns (DS925). Two carrier-side moves help and cost nothing on the
card:

- **TX_ENABLE and LOOP_HOLD on the module's MIO pins** (PS GPIO at 1.8 V, microseconds from software): 6 pins.
- **SPI_SCLK and SPI_MOSI shared by the three sites**, each keeping its own select and MISO: 4 pins. The FPGA then
  writes the three cards' VCXO DACs one after another, about 1 us each.

Even with both, three complete cards are 13 pins short. What fits:

| plan | sites | latency signals on HD | left out | spare |
|---|---|---|---|---|
| **A (chosen)** | E and N complete (D+2); W carries the radio only | W's SGN_I (+0.46 ns) | W's 7 inputs and 6 outputs from the PL (5.1: one fast, twelve slow through the PS) | 2 HD pins: W's IN0 (5.1) |
| B | all three with ZCU102 J4's set | W's QW3, QW4, SGN_I, IN0, IN1 (+0.46 ns each) | IN4-IN6, OUT4, OUT5 on every site | 6 HD pins |
| two carriers | two complete sites on each | none | nothing | a signal between carriers pays an FPGA-to-FPGA hop |

**Why A:** two cards get everything D+2 added, every latency signal on an HP pin and each card in one bank, as on
ZCU102 J5. The third card's radio keeps its whole latency path on HP but for the sign of I. A link that needs no
detectors or triggers, such as a verifier-to-verifier synchronization link, belongs on W. **B** suits a station
whose three links all need detector inputs and triggers, at +0.46 ns on W's inputs and without the jacks D+2 added.
Which is right depends on what each station's three links do: that is Jason's (and the collaborators') call.

### 5.1 Site W's jacks (Prompts 93-94)

**What W lacks is exactly its jacks' lines:** IN0-IN6 (the seven single-threshold inputs, LVDS from the card's
comparators; IN0 and IN1 are the answer leg's, IN2 the 1 pps by convention) and OUT0-OUT5 (single-ended at VADJ;
OUT0-OUT3 the fast ones). Its radio is whole: window comparators, sign, ADC, transmit pairs, reference clock,
serial bus, TX_ENABLE and LOOP_HOLD.

**No accessory takes a PL I/O pin** but the carrier's own 1 pps, planned on one of the two spare HD pins. The rest
is on MIO, on the PS-GTR lanes or on the GTH transceivers, and those pins cannot serve as PL I/O. (AMD's kits put
the fan enable, the SFP+ sideband and the KR260's two PL Ethernet ports on PL pins; here the fan and the SFP+
sideband are on I2C and the Ethernet ports on the PS.)

**IN0 at full speed on the two spare HD pins** (+0.46 ns, the same as W's SGN_I): the FPGA gets the 1 pps from the
E and N cards' IN2 jacks, cabled from the carrier's 1 pps outputs, so a pin of its own adds nothing. W's answer
leg then has a detector input. The two pins must be a true P/N pair: to check in the package file (section 10,
step 2).

**The other twelve through the PS's I2C, for slow I/O** (one segment of the TCA9548A):

| direction | parts (JLCPCB, 2026-12-16) | levels |
|---|---|---|
| IN1-IN6 in | two quad LVDS receivers DS90LV048A (359), 100 Ohm across each pair at the receiver, into a TCA6416A (24,412) with its ports at 3.3 V | LVDS in, 3.3 V CMOS to the expander |
| OUT0-OUT5 out | a second TCA6416A with its ports on W's VADJ (1.8 V): off whenever VADJ is, so nothing drives a card that is not powered | 1.8 V CMOS, as the card expects |

- **Speed:** I2C at 400 kHz, about 50 us a read or write; from software about a kilohertz, with the input
  expander's interrupt on one MIO pin for edges. Levels only: a comparator pulse shorter than the next read is
  missed. Uses: gates and enables out; switches, alarms and slow logic levels in.
- **If W's inputs ever need counting or time-stamping**, the expander pair gives way to a small FPGA on the PS's SPI
  (LVDS inputs, clocked from the station's 10 MHz): pulses counted and stamped to a few nanoseconds, outputs fired
  at scheduled times, read out microseconds later. Not planned now (the iCE40UP5K is not in stock at JLCPCB).
- The input expander's ten spare lines take the M.2 slots' CLKREQ# and PEWAKE# (section 6), the output
  expander's ten spare lines stay free at 1.8 V.

## 6. The PS side (no PL pins)

MIO banks 501 and 502 are 1.8 V, powered by the module. The layout follows the KV260 where it can, because its
device tree and Linux support exist.

| function | where | parts (JLCPCB stock, 2026-12-15) |
|---|---|---|
| Ethernet | GEM3 RGMII on MIO64-75, MDIO on MIO76-77 (as the KV260) | DP83867CR (121), RJ45 with magnetics |
| second Ethernet (optional) | GEM1 SGMII on PS-GTR lane 1 | DP83867CR in SGMII mode |
| USB 2.0 | USB0 ULPI on MIO52-63 (as the KV260) | USB3320C (8,320) |
| USB 3 hub, four ports | USB0 on PS-GTR lane 2 (as both kits) | USB5744 (528), port power switches; 900 mA a port |
| NVMe SSD or Wi-Fi (Prompt 88) | PCIe Gen2 x1 on PS-GTR lane 0, to either slot through a 2:1 PCIe switch set from software before the PCIe is brought up: the PS has one PCIe controller, and an SSD (key M) and a Wi-Fi card (key E) do not fit one socket | key M socket (MDT420M03001, 820), 2242 or 2280; key E socket, 2230, with a USB 2.0 port from the hub for the card's Bluetooth; HD3SS3212 (2,943); each slot its own 100 MHz reference |
| storage on the module | QSPI 512 Mb on MIO bank 500 (boot firmware) and eMMC 16 GB on MIO13-23 (the system), both on a production K26 (DS987); AMD documents booting QSPI to eMMC. The starter kits' module has no eMMC | - |
| microSD | SD1, 4-bit, on bank 501 (as the KV260): recovery and updates, since the system lives on the eMMC | NVT4858 translator for 3.3 V cards (2,683), TF-01A socket |
| JTAG and UARTs | module JTAG (1.8 V, through a translator); UART1 on MIO36/37; channel A JTAG, B to D UARTs | FT4232HL (2,648 on 2026-12-16) behind a USB-C receptacle wired as a USB 2.0 device (5.1 kOhm on CC1 and CC2), powered from the cable, with its EEPROM; written by Vivado's program_ftdi, which supports the FT232H, FT2232H and FT4232H (UG908), not the FT4232HP (none at JLCPCB); 14-pin JTAG header beside it |
| control | about 12 spare bank-501 pins: TX_ENABLE and LOOP_HOLD for each site (6), the switch's SEL and the two slots' PERST# (3), the site W input expander's interrupt (1), the hub and PHY resets. Over-subscribed once the M.2 slots came in: their CLKREQ# and PEWAKE# go to site W's input expander (5.1), further resets to an I2C expander if the pin map comes up short | - |
| I2C | I2C1 on MIO24/25 (bank 500), through a switch | TCA9548A (10,450) at 0x74 (the module uses 0x70) |

### 6.1 The two M.2 slots: which card is in (Prompt 92)

**The switch detects nothing.** The HD3SS3212 is a passive two-channel 2:1 switch (one PCIe lane's transmit and
receive pairs): SEL picks port B or C, OEn low enables it, and the unselected port sees a 20 kOhm pull-down
(TI SLASE74F). Detection has to come from the slots, and the M.2 pinout gives little: **a key E slot has no
presence pin**, and a key M slot's pin 69 (PEDET) tells a SATA SSD (grounded) from a PCIe one (open) but not a
PCIe SSD from an empty slot (congatec AN43, Socket 3; the CONFIG_0-3 presence table there is Socket 2's).

**The presence test: each slot's CLKREQ#.** It is the card's open-drain request for the reference clock, pulled up
on the carrier. A powered card pulls it low to get the clock it trains the link with, since a host may gate the
clock on it. An empty slot reads high. (That every card does so is to confirm in the PCIe M.2 specification; until
then the fallback below covers a card that does not.) Both slots' PERST# and the switch's SEL are MIO GPIOs; CLKREQ# and PEWAKE# go to an I2C expander (5.1).
Each slot keeps its own free-running 100 MHz reference, so CLKREQ# gates nothing.

**On every boot**, before Linux brings the PCIe up (the PS's link training runs once, at the driver's probe), a
U-Boot script (`boot.scr` on the eMMC or microSD, no change to AMD's boot firmware in QSPI) reads the two CLKREQ#
lines (on site W's input expander, 5.1, which U-Boot's pca953x driver reads) and sets SEL:

| key M (SSD) | key E (Wi-Fi) | SEL | held in reset (PERST# low) |
|---|---|---|---|
| in | empty | M | E |
| empty | in | E | M |
| in | in | M, unless the U-Boot variable `m2_pcie=wifi` | the other slot |
| empty | empty | M | both |

The setting is latched for the whole boot: SEL must not follow CLKREQ# live, because a card in L1 power substates
releases it. Changing slots means a reboot. **Fallback:** if no PCIe device enumerates, a service flips SEL,
releases the other slot's PERST# and rebinds the PCIe driver once.

**Both in, nothing breaks.** The unselected card sits in reset behind the switch's off port, still powered (its
idle draw, under 0.5 W, is in the budget). The Wi-Fi card's USB 2.0 port is not switched, so its Bluetooth works
while the SSD has the PCIe lane; its Wi-Fi does not. A SATA M.2 SSD (PEDET low) is reported and left in reset: the
lane is PCIe.

**Not mechanically exclusive:** each slot has its own room, so a Wi-Fi card can stay in for its Bluetooth, and
moving between an SSD and Wi-Fi means a reboot, not a screwdriver. If board space runs short, the key E card's
area can overlap the key M card's beyond 42 mm, so that a 2280 SSD and a Wi-Fi card cannot both go in. Both
working at once would take a PCIe packet switch (Pericom PI7C9X2G303, three-port Gen2; 10 at JLCPCB on
2026-12-16) in place of the HD3SS3212.

**Coupling:** the PS's transmit pair gets its 0.1 uF capacitors on the carrier between the module and the switch
(the module has none on the data lanes); each card carries its own. So each direction has its capacitors on one
side of the switch, as TI requires, with the switch's common mode set by the receiver (0-2 V).

PS-GTR lane 3 stays free (a DisplayPort lane, or USB1 3.0). Which protocol each lane may carry is in UG1085, not yet
read: the lanes above follow AMD's own kits and the PCIe x1 rule of lane 0, to be checked there.

## 7. Transceivers and clocks

- **Two SFP+ cages on GTH lanes 0 and 1** (20-pin connector TE 1888247-1, 5,432; the cage still to choose; the
  KR260 uses lane 2), for 10 GbE or a timing
  link between stations, never in the latency path. Sideband lines through an I2C expander (no PL pin is left at
  3.3 V: every HD bank serves the cards at 1.8 V). Lanes 2 and 3 free.
- **The station's reference:** 10 MHz and 1 pps in on SMA (from a GPSDO), into an **LMK05318** network
  synchronizer (166 in stock): its DPLL locks to either (the 1 pps input to confirm in its data sheet, not yet read), holds over on its own oscillator, and makes
  - the GTH reference (156.25 MHz) and a fabric clock on GTH_REFCLK1 (the PL takes it through BUFG_GT, to confirm in UG576: no PL pin);
  - **10 MHz and 1 pps for each card's REF IN and IN2 jacks** on SMA, so the three cards and the FPGA share one
    reference;
  - the 1 pps into the FPGA through the E and N cards' IN2 jacks (5.1), so plan A's two spare HD pins go to W's IN0.
- **The PS-GTR references** (100 MHz PCIe, 26 MHz USB, 125 MHz SGMII) from an LMK03328 (2,600).
- **GPS:** as asked, a USB receiver on the hub for position and time of day. A USB receiver's pulse per second is
  not usable for timing; the 1 pps input is for a GPSDO (or `../GPSDO-PYNQ-Z2`).

## 8. Power

**12 V in, up to about 100 W:**

| load | at most |
|---|---|
| K26 (5 V, 3 A) | 15 W |
| three cards (12 V, 1.12 A each) | 40 W |
| four USB ports (5 V, 0.9 A each) | 18 W |
| NVMe (3.3 V, 2.5 A) | 8 W |
| two SFP+, PHY, hub, clocks, fan, VCCO and VADJ | about 10 W |
| **total, with converter losses** | **about 98 W: 8.2 A at 12 V** |

- **In:** a Molex Mini-Fit Jr 2x2 (39-30-1040, 1,108), 9 A a pin; reverse and surge protection; a 12 V 10 A supply.
- **12 V to each site through its own eFuse** (TPS259474L, 7,091): limit set above the card's 1.12 A, enabled from
  software, with its current read back (INA226, 11,165).
- **5 V for the module** from its own buck (TPS56637, 3,403), at most 50 mV peak to peak, monitored at 0x40 as AMD
  recommends; separate bucks for USB 5 V, 3.3 V (TPS56A37, 10,609) and 1.8 V.
- **Sequencing (K26_FACTS 1.6):** release PWROFF_C2M_L when 5 V is good; PS-peripheral supplies on VCCOEN_PS_M2C;
  every PL VCCO (all 1.8 V) only on VCCOEN_PL_M2C; off again when those drop, and 2 s before another power-up.
- **Each site's VADJ** behind its own switch, on only while the PL VCCOs are on, and from software after the card's
  EEPROM is read (the card's supplies never wait for it). 3P3VAUX always on.
- VCC_BATT grounded (no battery): the station's time comes from GPS or the network.

### 8.1 Power over Ethernet (Prompt 88; decided in Prompt 92: Type 4, ORed with the 12 V input by ideal diodes)

The PS's RJ45 (GEM3) takes PoE. The power comes off the jack's centre taps before the PHY, so which MAC the port
serves changes nothing; the gigabit link runs on the same four pairs. 12 V from PoE and from the 12 V input are
joined by ideal diodes (as Antmicro's K26 board), so either powers the station.

| PoE | at the carrier (802.3) | at 12 V (about 92 %) | cards, beside the station's typical 21 W |
|---|---|---|---|
| 802.3at, PoE+ (class 4) | 25.5 W | 23 W | none |
| 802.3bt Type 3 (class 6) | 51 W | 47 W | two (21 + 2 x 11.7 = 44 W) |
| **802.3bt Type 4 (class 8)** | **71.3 W** | **65 W** | **three (21 + 3 x 11.7 = 56 W)** |

- **The station's typical 21 W at 12 V:** the module about 8 W, the carrier about 4 W (two PHYs, the hub, the two
  clock chips, the fan), an NVMe SSD about 3 W, Wi-Fi and GPS about 2 W, one SFP+ about 1 W, through 90 % bucks.
  A card is 11.7 W typical, 13.4 W at most (974 mA and 1.12 A at 12 V).
- **Type 4 runs three cards, not every load at its maximum at once:** the module at 15 W, the SSD at 8 W and four
  USB ports at 0.9 A with three cards at 13.4 W come to about 80 W. Software reads every site's current (INA226)
  and the PoE class the PD controller reports, and keeps the USB ports to Wi-Fi and GPS. A station that needs
  everything at once takes the 12 V input.
- **Parts:** TI TPS2373-4 (Type 4 PD interface; 3,159 at JLCPCB on 2026-12-16), two bridges (or LT4321 ideal-diode
  bridges, 26), an isolated 12 V converter of about 70 W (an active-clamp forward; its controller to choose), and an
  RJ45 with magnetics rated for 802.3bt four-pair power. Surge protection at the jack for a cable from a roof.
- **The injector:** an 802.3bt Type 4 (90 W) switch port or midspan.

## 9. Mechanics and heat

- **Module connectors:** two ADM6-60-01.5-L-4-2-A, 66.612 +/- 0.04 mm apart; standoffs Samtec JSOM-0515-01
  (press-fit) or Wurth 9774050960R (SMT, as Antmicro). **JLCPCB has no ADM6 in stock** (C3649973, 0 on
  2026-12-15): global sourcing, or bought and sent.
- **FMC:** three LPC sockets ASP-134603-01 (266 in stock); standoffs at the cards' four standard holes.
- **The overhangs:** the carrier and the three cards stand on one baseplate (laser-cut or printed, drawn from
  `gen/floorplan.py`), with posts under each card's three overhang holes, so a torque wrench on any jack loads the
  plate and not the FMC connector.
- **Outdoors:** the K26I (industrial grade: -40 to 100 C junction, against the K26C's 0 to 85 C) for the stations by
  the antennas.
- **Heat:** the module under a fan-sink rated 15 W on a 12 V fan header with PWM and tachometer (EMC2301, 869); the
  cards' hot parts are on their overhangs in free air.
- **LEDs:** every carrier LED, the RJ45's included, through one switch set from software (an optics lab). The
  module's own LEDs, if any, need a cloth.

## 10. Method and next steps

The card's method (`../CostasLink-FMC/docs/METHOD.md`): the circuit as a typed model, the schematic drawn from it
by programs, the board generated and checked by gates. Before any toolbox file is taken from the card, a manifest
says which are shared (byte-identical, checked), forked or home (CLAUDE_PCB.md 43).

1. ~~Jason decides section 5, the NVMe slot, the second Ethernet port and the second SFP+~~: plan A, all three kept
   (Prompt 88).
2. The K26 pinout: the package file for xck26-sfvc784 (true P/N pairs on HD), UG1085 (PS-GTR lanes, MIO groups),
   and a pin map script checked from two sources, as the card's `tools/fmc_carriers.py`.
3. The model and the schematic; the power tree with its budget as a script.
4. The board: stackup (8 layers, as the card), the module footprint to UG1091's drawing, placement, routing, gates.

What only a person can fetch: `docs/TO_FETCH.md`.
