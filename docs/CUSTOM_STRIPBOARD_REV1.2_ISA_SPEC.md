# Stripboard Rev 1.2 — 16-Bit ISA Prototyping Platform (JDR-PR10 Heritage)
## Hardware Engineering Specification & Bus Decoding Guide

[![License: LGPL v3](https://img.shields.io/badge/License-LGPL_v3-blue.svg)](https://www.gnu.org/licenses/lgpl-3.0)
[![EDA: Lepton-EDA](https://img.shields.io/badge/EDA-Lepton--EDA-green.svg)](https://github.com/lepton-eda/lepton-eda)
[![PCB: pcb-rnd](https://img.shields.io/badge/PCB-pcb--rnd-orange.svg)](http://repo.hu/projects/pcb-rnd/)
[![Bus: 16--Bit_ISA_AT](https://img.shields.io/badge/Bus-16--Bit_ISA_AT-gold.svg)]()
[![Form Factor: 3/4 AT](https://img.shields.io/badge/Form_Factor-3%2F4_AT_Card-brightgreen.svg)]()

---

## 1. Executive Summary & Design Heritage

**Custom Stripboard Rev 1.2** is a high-density, professional **16-bit ISA (Industry Standard Architecture / IBM PC-AT)** prototyping expansion card designed for retrocomputing hardware engineers, vintage computer restorations, industrial instrumentation, and educational digital design.

Inspired directly by the classic **JDR Microdevices JDR-PR10 16-Bit Prototype ISA Board**, this platform eliminates the tedious, error-prone manual wire-wrapping of bus decoders by integrating a **pre-routed, standardized I/O address decoding and bus buffering bay** directly on the card, alongside over **2,000 plated through-hole (PTH) prototyping pads** arranged in stripboard and breadboard banks with interleaved heavy-duty power rails.

### Core Reference Lineage:
1. **JDR Microdevices JDR-PR10 (Main Reference):** Classic 16-bit AT prototype card featuring onboard I/O decoding logic (74LS688 comparator, DIP switch, 74LS138 decoder, PAL/GAL socket, 74LS245 transceivers), gold-plated edge fingers, and rear bracket I/O support.
2. **IBM Personal Computer AT Prototype Adapter ([proto_atibm.jpg](https://www.retrotechnology.com/herbs_stuff/proto_atibm.jpg) & [Bitsavers Tech Ref Apr84](https://bitsavers.org/pdf/ibm/pc/cards/Technical_Reference_Options_and_Adapters_Volume_1_Apr84.pdf)):** Official IBM full-length ($13.12\text{ in} \times 4.8\text{ in}$ / $333.25\text{ mm} \times 121.92\text{ mm}$) development card (Part #6139140 / Hardware Reference Library 1984), establishing the 16-bit bus cycle select jumper (`J1` / `J_16BIT` asserting `/IOCS16` and `/MEMCS16`), $12.7\text{ mm}$ ($0.5\text{ in}$) component clearance envelope, and universal 37-pin D-shell rear bracket footprint.
3. **TexElec 8-Bit ISA Prototype Card v1.0 ([Product](https://texelec.com/product/8-bit-isa-prototype-card-v1-0-pcb/) & [Schematic PDF](https://texelec.com/wp-content/uploads/2018/04/ISA-Device-Board.pdf)):** Modern commercial design confirming the 74HCT688 comparator (`0x000`..`0x3FC` DIP-switch base address mapping) + 74HCT245 bidirectional transceiver topology with dedicated exposed address, control, and IRQ header pins.
4. **profdc9/ISACard ([GitHub](https://github.com/profdc9/ISACard)):** Active open-source ISA expansion card uniting an **ATmega328P microcontroller** with 82C55 PPI, ROM, and SPI Wiznet W5500 / SD-card interfaces on vintage PC buses.
5. **Monotech Low-Cost 8-Bit ISA Prototype Card ([Store](https://monotech.fwscart.com/product/low-cost-8-bit-isa-prototype-card) & [GitHub](https://github.com/monotech/ISA-Prototype-Card)):** Open-source $100 \times 100\text{ mm}$ ($10 \times 10\text{ cm}$) budget form factor for inexpensive prototyping.
6. **Full-Length Wire-Wrap AT Prototype Board ([proto_wire1.jpg](https://www.retrotechnology.com/herbs_stuff/proto_wire1.jpg)):** High-density plated through-hole matrix with dedicated edge power bus rails (+5V and 0V/GND) and front card-guide retention tab.
7. **Bauteile24 Full-Length 8-Bit ISA Prototyping Card (Tindie):** Dedicated test point breakout row adjacent to card edge fingers with clear silkscreen signal labelling.
8. **Andrew's ISA Bread Board v1.1 (Andavno.com #783):** Modular rapid prototyping and signal grouping methodology.
9. **PCBWay "Another 8 bit ISA prototyping board with bus strips":** Continuous power and ground bus strips across prototyping columns.
10. **Hackaday Guide to Hacking Processor Buses ([Hackaday 2021](https://hackaday.com/2021/01/06/you-got-something-on-your-processor-bus-the-joys-of-hacking-isa-and-pci/)):** Maya Posch's comprehensive guide on interfacing custom logic to legacy processor buses, emphasizing tri-state transceiver isolation (74LS245), wait-state generation (`IO_CH_RDY`), zero-wait-state speedup (`/NOWS`), and bus address latching (`BALE`).
11. **EEVblog & Retrocomputing Community Archives:** Mechanical tolerances, bracket alignment, slot insertion chamfering, and gold-finger plating specifications.

---

## 2. Mechanical Specifications & Dimensions

```
  0,0 ───────────────────────────────────────────────────────────── 8500,0 mil
  │  SILKSCREEN BRANDING & TITLE                                      │
  │  ┌─────────────────────────────────────────────────────────────┐  │
  │  │ UPPER PROTOTYPING BAY (78 Columns x 18 Rows = 1,404 Pads)   │  │
  │  │ Continuous +5V & GND Copper Rails Interleaved Every 3 Rows  │  │
  │  └─────────────────────────────────────────────────────────────┘  │
  │  ┌─────────────────────────┐  ┌────────────────────────────────┐  │
  │  │ I/O DECODING BAY        │  │ LOWER PROTOTYPING BAY          │  │
  │  │ 74LS688 Base Comparator │  │ (45 Columns x 12 Rows = 540 P.)│  │
  │  │ 8-Position DIP Switch   │  │ Interleaved +5V & GND Rails    │  │
  │  │ 74LS138 Sub-Decoder     │  └────────────────────────────────┘  │
  │  │ Dual 74LS245 Bus Buffers│                                      │
  │  │ Optional GAL16V8 PLD    │                                      │
  │  └─────────────────────────┘                                      │
  │  SIGNAL BREAKOUT TEST POINTS (98 PLATED PADS WITH SILK LEGENDS)   │
  │  400,4200 mil ───┐           ┌───────┐                      4200 mil
  │  BRACKET TAB     │  8-BIT    │ 400mil│ 16-BIT EXTENSION     │
  │  M3 HOLE         │  62 PINS  │ NOTCH │ 36 PINS              │
  └──────────────────┴───────────┴───────┴──────────────────────┘ 4520 mil
                     700..3750mil        4200..5950mil
```

### Physical Parameters:

| Dimension / Feature | Imperial (mil / in) | Metric (mm) | Engineering Notes |
| :--- | :--- | :--- | :--- |
| **Board Length ($W$)** | $8500.00\text{ mil}$ ($8.500\text{ in}$) | $215.90\text{ mm}$ | Standard 3/4 AT expansion length; fits all ATX/Baby-AT cases |
| **Card Body Height ($H_{body}$)** | $4200.00\text{ mil}$ ($4.200\text{ in}$) | $106.68\text{ mm}$ | Standard AT card height above slot rail |
| **Total Height ($H$)** | $4520.00\text{ mil}$ ($4.520\text{ in}$) | $114.81\text{ mm}$ | Including $320\text{ mil}$ edge finger connector tabs |
| **PCB Thickness** | $62.00\text{ mil} \pm 10\%$ | $1.57\text{ mm} \pm 0.15\text{ mm}$ | Standard nominal $1.60\text{ mm}$ FR-4 for correct card slot friction |
| **8-Bit Section Tab Width** | $3050.00\text{ mil}$ ($3.050\text{ in}$) | $77.47\text{ mm}$ | 31 contact positions @ $100\text{ mil}$ ($2.54\text{ mm}$) pitch |
| **Keying Notch Width** | $400.00\text{ mil}$ ($0.400\text{ in}$) | $10.16\text{ mm}$ | Skips exactly 4 pin positions; separates 8-bit from 16-bit slot |
| **16-Bit Extension Tab Width**| $1750.00\text{ mil}$ ($1.750\text{ in}$) | $44.45\text{ mm}$ | 18 contact positions @ $100\text{ mil}$ ($2.54\text{ mm}$) pitch |
| **Gold Edge Finger Width** | $60.00\text{ mil}$ ($0.060\text{ in}$) | $1.52\text{ mm}$ | Provides $40\text{ mil}$ clearance gap between fingers |
| **Gold Edge Finger Length** | $280.00\text{ mil}$ ($0.280\text{ in}$) | $7.11\text{ mm}$ | Extended insertion contact surface |
| **Edge Bevel / Chamfer** | $45^\circ\text{ angle } \times 0.5\text{ mm}$ | $0.50\text{ mm}$ | Chamfered leading edge for effortless motherboard slot insertion |
| **Mounting Holes** | $2\times \text{M3 } (126.0\text{ mil} / 3.2\text{ mm})$ | $\varnothing\,3.20\text{ mm}$ | Plated holes for standard metal slot bracket attachment |
| **Prototyping Pad Grid** | $100.00\text{ mil}$ pitch ($0.100\text{ in}$) | $2.54\text{ mm}$ | Plated through-hole $\varnothing\,80\text{ mil}$ pad, $\varnothing\,35\text{ mil}$ drill |

---

## 3. Complete 98-Pin ISA Bus Pinout & Signal Schedule

### 3.1 Primary 8-Bit Connector (62 Contacts: Side A & Side B)

| Pin | Side B (Solder Side) | Function / Notes | Pin | Side A (Component Side) | Function / Notes |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **B1** | `GND` | Ground Reference ($0\text{ V}$) | **A1** | `/IO_CH_CHK` | Active-low I/O Channel Check / Parity Error |
| **B2** | `RESET_DRV` | System Reset (Active High) | **A2** | `D7` | Data Bus Bit 7 (MSB for 8-bit) |
| **B3** | `+5V` | Primary Logic Power Rail | **A3** | `D6` | Data Bus Bit 6 |
| **B4** | `IRQ2 / IRQ9` | Interrupt Request 2 (Cascaded to IRQ9) | **A4** | `D5` | Data Bus Bit 5 |
| **B5** | `-5V` | Negative $5\text{ V}$ Bias (if fitted) | **A5** | `D4` | Data Bus Bit 4 |
| **B6** | `DRQ2` | DMA Request Channel 2 (Floppy) | **A6** | `D3` | Data Bus Bit 3 |
| **B7** | `-12V` | Negative $12\text{ V}$ RS-232 Rail | **A7** | `D2` | Data Bus Bit 2 |
| **B8** | `/NOWS / /SRDY`| Zero Wait State (Speedup handshake) | **A8** | `D1` | Data Bus Bit 1 |
| **B9** | `+12V` | Positive $12\text{ V}$ Motor/Analog Rail | **A9** | `D0` | Data Bus Bit 0 (LSB) |
| **B10**| `GND` | Ground Reference | **A10**| `IO_CH_RDY` | I/O Ready (Pull Low to insert wait states) |
| **B11**| `/SMEMW` | Standard Memory Write (below 1MB) | **A11**| `AEN` | Address Enable ($0 = \text{CPU}, 1 = \text{DMA}$) |
| **B12**| `/SMEMR` | Standard Memory Read (below 1MB) | **A12**| `A19` | Address Bus Bit 19 |
| **B13**| `/IOW` | Active-low I/O Port Write strobe | **A13**| `A18` | Address Bus Bit 18 |
| **B14**| `/IOR` | Active-low I/O Port Read strobe | **A14**| `A17` | Address Bus Bit 17 |
| **B15**| `/DACK3` | DMA Acknowledge Channel 3 | **A15**| `A16` | Address Bus Bit 16 |
| **B16**| `DRQ3` | DMA Request Channel 3 | **A16**| `A15` | Address Bus Bit 15 |
| **B17**| `/DACK1` | DMA Acknowledge Channel 1 | **A17**| `A14` | Address Bus Bit 14 |
| **B18**| `DRQ1` | DMA Request Channel 1 | **A18**| `A13` | Address Bus Bit 13 |
| **B19**| `/REFRESH` | DRAM Refresh Cycle Active Low | **A19**| `A12` | Address Bus Bit 12 |
| **B20**| `BCLK` | Bus Clock ($4.77\text{ MHz} \sim 8.33\text{ MHz}$) | **A20**| `A11` | Address Bus Bit 11 |
| **B21**| `IRQ7` | Interrupt Request 7 (LPT1 / Parallel) | **A21**| `A10` | Address Bus Bit 10 |
| **B22**| `IRQ6` | Interrupt Request 6 (Floppy Disk) | **A22**| `A9` | Address Bus Bit 9 (Standard 10-bit MSB) |
| **B23**| `IRQ5` | Interrupt Request 5 (XT Hard Disk / LPT2) | **A23**| `A8` | Address Bus Bit 8 |
| **B24**| `IRQ4` | Interrupt Request 4 (COM1 Serial) | **A24**| `A7` | Address Bus Bit 7 |
| **B25**| `IRQ3` | Interrupt Request 3 (COM2 Serial) | **A25**| `A6` | Address Bus Bit 6 |
| **B26**| `/DACK2` | DMA Acknowledge Channel 2 (Floppy) | **A26**| `A5` | Address Bus Bit 5 |
| **B27**| `T/C` | Terminal Count (DMA Completion Pulse) | **A27**| `A4` | Address Bus Bit 4 |
| **B28**| `BALE` | Bus Address Latch Enable | **A28**| `A3` | Address Bus Bit 3 |
| **B29**| `+5V` | Primary Logic Power Rail | **A29**| `A2` | Address Bus Bit 2 |
| **B30**| `OSC_14M` | $14.31818\text{ MHz}$ Oscillator Clock | **A30**| `A1` | Address Bus Bit 1 |
| **B31**| `GND` | Ground Reference | **A31**| `A0` | Address Bus Bit 0 |

---

### 3.2 16-Bit AT Extension Connector (36 Contacts: Side C & Side D)

| Pin | Side D (Solder Side) | Function / Notes | Pin | Side C (Component Side) | Function / Notes |
| :---: | :--- | :--- | :---: | :--- | :--- |
| **D1** | `/MEMCS16` | 16-Bit Memory Cycle Select (Open Collector)| **C1** | `/SBHE` | System Byte High Enable ($0 = \text{Upper D8..15}$) |
| **D2** | `/IOCS16` | 16-Bit I/O Cycle Select (Open Collector) | **C2** | `LA23` | Unlatched Address Bit 23 |
| **D3** | `IRQ10` | Interrupt Request 10 | **C3** | `LA22` | Unlatched Address Bit 22 |
| **D4** | `IRQ11` | Interrupt Request 11 | **C4** | `LA21` | Unlatched Address Bit 21 |
| **D5** | `IRQ12` | Interrupt Request 12 (PS/2 Mouse) | **C5** | `LA20` | Unlatched Address Bit 20 |
| **D6** | `IRQ15` | Interrupt Request 15 (Secondary IDE) | **C6** | `LA19` | Unlatched Address Bit 19 |
| **D7** | `IRQ14` | Interrupt Request 14 (Primary IDE) | **C7** | `LA18` | Unlatched Address Bit 18 |
| **D8** | `/DACK0` | DMA Acknowledge Channel 0 | **C8** | `LA17` | Unlatched Address Bit 17 |
| **D9** | `DRQ0` | DMA Request Channel 0 | **C9** | `/MEMR` | Full 16MB Memory Read Active Low |
| **D10**| `/DACK5` | DMA Acknowledge Channel 5 (16-bit) | **C10**| `/MEMW` | Full 16MB Memory Write Active Low |
| **D11**| `DRQ5` | DMA Request Channel 5 (16-bit) | **C11**| `D8` | Data Bus Bit 8 |
| **D12**| `/DACK6` | DMA Acknowledge Channel 6 (16-bit) | **C12**| `D9` | Data Bus Bit 9 |
| **D13**| `DRQ6` | DMA Request Channel 6 (16-bit) | **C13**| `D10` | Data Bus Bit 10 |
| **D14**| `/DACK7` | DMA Acknowledge Channel 7 (16-bit) | **C14**| `D11` | Data Bus Bit 11 |
| **D15**| `DRQ7` | DMA Request Channel 7 (16-bit) | **C15**| `D12` | Data Bus Bit 12 |
| **D16**| `+5V` | Primary Logic Power Rail | **C16**| `D13` | Data Bus Bit 13 |
| **D17**| `/MASTER` | Bus Master DMA Active Low | **C17**| `D14` | Data Bus Bit 14 |
| **D18**| `GND` | Ground Reference | **C18**| `D15` | Data Bus Bit 15 (MSB for 16-bit word) |

---

## 4. I/O Bus Address Decoding Architecture (JDR-PR10 Heritage)

A critical limitation of generic protoboards is that every prototype requires dozens of patch wires just to decode an I/O base address and isolate the PC data bus. The **Rev 1.2** embeds an industrial, battle-tested hardware decode subsystem:

```
 ISA Address Bus A2..A9 ───► [P0..P7]
                             [ U1: 74LS688 ] ──► /P=Q (BASE_MATCH_L)
 DIP-8 Switch SW1 + RN1 ───► [Q0..Q7]             │
                                                  ├─────────────────────────┐
 ISA Control Line AEN ─────► /G (Enable)          │                         │
                                                  ▼ /G2A                    ▼ /OE
 ISA Address Lines A0..A2 ─► [A, B, C]     [ U2: 74LS138 ]             [ U3/U4: 74LS245 ]
                             [ U2: 74LS138 ]                           Octal Transceivers
                             │                                         │
                             ▼                                         ▼
                     /CS0../CS7 (8 Devices)                   Buffered Data BD0..BD15
```

### 4.1 Functional Operation:
1. **Base Address Comparison (U1: 74LS688):**
   - Inputs $P_0 \dots P_7$ connect to ISA address lines $A_2 \dots A_9$ (or $A_3 \dots A_{10}$).
   - Inputs $Q_0 \dots Q_7$ connect to the 8-position DIP switch `SW1`, pulled up to $+5\text{ V}$ by $10\text{ k}\Omega$ resistor network `RN1`.
   - The active-low enable $\overline{G}$ is wired to **`AEN`** (Address Enable). When the CPU is executing a bus cycle ($AEN = 0$), the comparator is active. During DMA transfers ($AEN = 1$), $\overline{G}$ is held high, completely disabling the card to prevent DMA bus collisions.
   - When the address on the ISA bus matches `SW1`, output $\overline{P=Q}$ asserts **LOW** (`BASE_IO_MATCH_L`).
2. **Sub-Decoding / Chip Select Generation (U2: 74LS138):**
   - Address bits $A_0, A_1, A_2$ feed into inputs $A, B, C$ of the 74LS138.
   - Gate $\overline{G2A}$ is enabled by `BASE_IO_MATCH_L`.
   - Outputs $\overline{Y_0} \dots \overline{Y_7}$ provide **8 distinct active-low chip-select strobes** (`/CS0` to `/CS7`), each addressing an 8-byte or 1-byte register boundary!
3. **Bidirectional Data Bus Isolation (U3 & U4: 74LS245):**
   - Low byte transceiver `U3` buffers $D_0 \dots D_7 \leftrightarrow BD_0 \dots BD_7$.
   - High byte transceiver `U4` buffers $D_8 \dots D_{15} \leftrightarrow BD_8 \dots BD_{15}$.
   - Direction pin `DIR` is driven by $\overline{\text{IOR}}$. When the CPU is reading from the card ($\overline{\text{IOR}} = 0$), data flows from the card to the ISA bus. When writing ($\overline{\text{IOR}} = 1$), data flows from the bus to the card.
   - Output enable $\overline{\text{OE}}$ is driven by `BASE_IO_MATCH_L`. The board **never drives the PC bus** unless its base address has been matched by the comparator!
4. **Alternative Programmable Decode Socket (U5: GAL16V8 / PAL16L8):**
   - For custom decodes requiring unlatched high address lines ($LA_{17} \dots LA_{23}$), 16-bit word decodes ($\overline{\text{IOCS16}}$, $\overline{\text{SBHE}}$), or memory-mapped expansion ($C8000\text{h} \dots DFFFF\text{h}$), socket `U5` allows dropping in a programmed PLD directly.

### 4.2 Standard DIP Switch Configuration Table (10-Bit I/O Space):

| Target I/O Base | Hex Address Range | SW1 (P7..P0 = A9..A2) | Typical IBM PC Assignment |
| :---: | :---: | :---: | :--- |
| **`0x280`** | `0x280` – `0x29F` | `0 0 1 0 1 0 0 0` | Prototyping / Data Acquisition Card #1 |
| **`0x300`** | `0x300` – `0x31F` | `0 0 1 1 0 0 0 0` | **Standard Prototype Card Default (JDR-PR10 / Bauteile24)** |
| **`0x320`** | `0x320` – `0x33F` | `0 0 1 1 0 0 1 0` | Prototype Card #2 / Hard Disk Controller #2 |
| **`0x380`** | `0x380` – `0x39F` | `0 0 1 1 1 0 0 0` | Secondary SDLC / Bisync / Custom Card |

*(Note: Switch ON = Logic 0 / GND; Switch OFF = Logic 1 / Pull-up $+5\text{V}$)*

### 4.3 Bus Timing, Wait-State Injection & Control Signals (Hackaday Best Practices)

As emphasized by Maya Posch in Hackaday's analysis of processor bus hacking, the ISA bus provides direct access to raw CPU control lines, but proper bus etiquette is essential to prevent system lockups:

1. **Wait-State Injection (`IO_CH_RDY` on `JP_WAIT` Pin 1 / ISA Pin A10):**
   - Active-high open-collector signal normally pulled up to $+5\text{V}$ on the motherboard.
   - When communicating with slow peripherals (e.g. microcontroller SPI/UART bridges, slow LCDs, or analog converters), the prototype pulls `IO_CH_RDY` **LOW** during an active cycle.
   - The CPU immediately inserts wait states (freezing the bus cycle) until the prototype releases `IO_CH_RDY` back to HIGH!
2. **Zero Wait State Acceleration (`/NOWS` / `/ZEROWS` on `JP_WAIT` Pin 2 / ISA Pin B8):**
   - Active-low signal asserted by high-speed peripherals (e.g. fast SRAM or high-speed hardware buffers).
   - Asserting `/NOWS` instructs the motherboard chipset to skip the standard default 16-bit wait state (shortening the bus cycle from 3 to 2 clock cycles, or from 6 to 3 clock cycles for 8-bit cycles).
3. **Address Latch Timing (`BALE` on `JP_WAIT` Pin 3 / ISA Pin B28):**
   - Bus Address Latch Enable pulse asserts HIGH at the beginning of every CPU cycle while address lines are valid.
   - Peripherals use `BALE` falling edge to latch addresses into transparent latches (74LS373 / 74LS573) before the address bus can change or float.
4. **Channel Check & Hardware Error (`/IO_CH_CHK` on `JP_WAIT` Pin 4 / ISA Pin A1):**
   - Active-low open-collector line. Pulling `/IO_CH_CHK` LOW immediately triggers a Non-Maskable Interrupt (NMI) on the PC, causing a `"PARITY CHECK 2 / I/O CHANNEL CHECK"` diagnostic halt.
5. **16-Bit Word Transfer Select (`/IOCS16` on `J_16BIT` / ISA Pin D2):**
   - Open-collector signal pulled LOW by 16-bit cards whenever an address within their 16-bit decode range is asserted.
   - Tells the 80286/386 CPU that the card can execute a full 16-bit word transfer in a single cycle rather than breaking it up into two sequential 8-bit byte cycles.

---

## 5. Prototyping Matrix & Heavy-Duty Power Grid

The board features a vast prototyping matrix split into two major banks:
1. **Bank 1: Universal Combo DIL-600 / Overlapped DIL-300 Prototyping Bank ($X = 750 \dots 8300\text{ mil}$, $Y = 500 \dots 2100\text{ mil}$):**
   - **76 columns $\times$ 17 rows = 1,292 plated through-holes**.
   - **Triple-Row Hybrid Topology:**
     - Row 1 ($Y = 1000\text{ mil}$): Outer Top Pin Row (DIL-600 & DIL-300 Pin 1..N).
     - Row 2 ($Y = 1300\text{ mil}$): Intermediate Overlapped Row (DIL-300 Pin 2N..N+1 @ $300\text{ mil}$ pitch).
     - Row 3 ($Y = 1600\text{ mil}$): Outer Bottom Pin Row (DIL-600 Pin 2N..N+1 @ $600\text{ mil}$ pitch).
   - **Automatic Pad Fan-Out:** Row 2 is bridged to Row 3 via bottom copper traces. Both DIL-600 and DIL-300 chips enjoy **5 connected side pads on both pin rows** without sacrificing a single pad!
   - **Intra-Footprint Power:** Jumper-selectable `+V_BANK1` ($Y = 1100\text{ mil}$) and continuous `GND` ($Y = 1200\text{ mil}$) running directly inside the socket channel, with $100\text{ nF}$ under-the-socket decoupling sites.
2. **Bank 2: Dedicated DIL-300 Prototyping Bank ($X = 4400 \dots 8300\text{ mil}$, $Y = 2300 \dots 3600\text{ mil}$):**
   - **40 columns $\times$ 14 rows = 560 plated through-holes**.
   - Standard $300\text{ mil}$ row pitch with 5 tie pads on top ($Y = 2300 \dots 2700\text{ mil}$) and 5 tie pads on bottom ($Y = 3200 \dots 3600\text{ mil}$).
   - Independent `+V_BANK2` ($Y = 2900\text{ mil}$) and `GND` ($Y = 3000\text{ mil}$) rails selectable via `JP_VCC_BANK2`.
3. **Rear Bracket I/O Header Area ($X = 250 \dots 500\text{ mil}$):**
   - Standard dual-row 34-pin ($2\times 17$) box header footprint `IDC_HDR1/2`.
   - Directly maps to standard slot bracket cutouts for **DB25** or **DB37** external D-sub cables.

---

## 6. Manufacturing & Fabrication Guidelines

To ensure maximum signal integrity, insertion durability, and reliability inside vintage backplanes:

| Parameter | Specification | Purpose / Standard |
| :--- | :--- | :--- |
| **Base Material** | High-Tg FR-4 ($T_g \ge 150^\circ\text{C}$) | Prevents board warpage over full $215.9\text{ mm}$ span |
| **Layer Count** | 2 Layers (Double-Sided THT/PTH) | Cost-effective, easy to solder and rework |
| **Finished Thickness** | **$1.60\text{ mm} \pm 10\%$ ($0.062\text{ in}$)** | Mandatory for proper ISA edge connector socket retention |
| **Copper Weight** | $1\text{ oz}$ ($35\,\mu\text{m}$) outer | Robust power rails, high current capacity |
| **Surface Finish** | **ENIG (Au $\ge 2\,\mu\text{in}$) or Hard Gold (Au $\ge 30\,\mu\text{in}$)** | Hard gold on edge fingers prevents oxidation and wear from slot cycles |
| **Edge Connector Bevel** | **$45^\circ$ Chamfer on connector tab** | Eliminates damage to motherboard slot connector leaves upon insertion |
| **Solder Mask** | Classic IBM Green or Industrial Matte Black | Vintage aesthetic, high thermal resistance |
| **Silkscreen** | High-definition Crisp White (Legend both sides) | Full pin labeling for all 98 bus lines and decode signals |

---

## 7. Toolchain & Regeneration Commands

All PCB layouts, schematics, and high-resolution previews are 100% procedurally synthesized:

```bash
# 1. Regenerate custom Lepton-EDA symbols:
python3 lepton/rev1.2_isa/generate_symbols.py

# 2. Regenerate hierarchical Lepton schematic and export PNG:
python3 lepton/rev1.2_isa/build_rev1.2_schematic.py
cd lepton/rev1.2_isa && lepton-cli export -o stripboard_rev1.2_isa.png stripboard_rev1.2_isa.sch

# 3. Procedurally synthesize PCB layout and 300 DPI previews:
python3 lepton/rev1.2_isa/layout_isa_rev1.2.py

# 4. Master build via Makefile:
make -C lepton rev1.2
```

Outputs generated:
- Schematic: [`lepton/rev1.2_isa/stripboard_rev1.2_isa.sch`](file:///home/fred/C/fanControl/lepton/rev1.2_isa/stripboard_rev1.2_isa.sch)
- Schematic Graphic: [`lepton/rev1.2_isa/stripboard_rev1.2_isa.png`](file:///home/fred/C/fanControl/lepton/rev1.2_isa/stripboard_rev1.2_isa.png)
- PCB CAD Layout: [`lepton/rev1.2_isa/stripboard_rev1.2_isa.pcb`](file:///home/fred/C/fanControl/lepton/rev1.2_isa/stripboard_rev1.2_isa.pcb)
- Top Assembly Preview (300 DPI): [`lepton/rev1.2_isa/stripboard_rev1.2_isa_preview_300dpi.png`](file:///home/fred/C/fanControl/lepton/rev1.2_isa/stripboard_rev1.2_isa_preview_300dpi.png)
- Bottom Solder/Drill Preview (300 DPI): [`lepton/rev1.2_isa/stripboard_rev1.2_isa_bottom_preview_300dpi.png`](file:///home/fred/C/fanControl/lepton/rev1.2_isa/stripboard_rev1.2_isa_bottom_preview_300dpi.png)
