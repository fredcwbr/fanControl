# Custom Stripboard Rev 1.2 — Conceptual Specification
## Modular 16-Bit ISA Prototyping Platform with Self-Contained Power, Internal Bus & Stripboard Matrix

[![License: LGPL v3](https://img.shields.io/badge/License-LGPL_v3-blue.svg)](https://www.gnu.org/licenses/lgpl-3.0)
[![EDA: Lepton-EDA](https://img.shields.io/badge/EDA-Lepton--EDA-green.svg)](https://github.com/lepton-eda/lepton-eda)
[![PCB: pcb-rnd](https://img.shields.io/badge/PCB-pcb--rnd-orange.svg)](http://repo.hu/projects/pcb-rnd/)
[![Bus: 16--Bit_ISA_AT](https://img.shields.io/badge/Bus-16--Bit_ISA_AT-gold.svg)]()

---

## 1. Architectural Vision & System Topology

**Custom Stripboard Rev 1.2** is a modular, high-productivity hardware prototyping platform built in the standard **IBM PC/AT (16-bit ISA)** form factor. It addresses the common pain points of vintage computing development and modern mixed-voltage digital prototyping by establishing five distinct functional zones on a single expansion card:

```mermaid
flowchart TB
    subgraph PC_SIDE ["1. PC-Side Finger Bus Interface & Access Control"]
        ISA_EDGE["98-Pin ISA Edge Fingers (62-pin XT + 36-pin AT)"]
        DEC["Base Address Decoder (74LS688 + DIP-8) & Sub-Decoder (74LS138)"]
        CTRL["Access Control (/IOR, /IOW, BALE, AEN, IO_CH_RDY, /NOWS)"]
        XCVR["74LS245 / 74HCT245 Bidirectional Bus Transceiver"]
        ISA_EDGE --> DEC
        ISA_EDGE --> CTRL
        ISA_EDGE --> XCVR
    end

    subgraph PWR ["2. Self-Contained Multi-Rail Power Bay"]
        MOLEX["ATX Molex 4-Pin / SATA Extension (+12V, GND, +5V)"]
        LDO_33["+3.3V Low-Dropout Linear Regulator (LM1117-3.3)"]
        LDO_25["+2.5V Low-Dropout Linear Regulator (LM1117-2.5)"]
        PWR_SEL["Power Source Selector Jumpers (ISA vs. External Molex)"]
        MOLEX --> PWR_SEL
        ISA_EDGE -.-> PWR_SEL
        PWR_SEL --> LDO_33
        PWR_SEL --> LDO_25
    end

    subgraph INT_BUS ["3. JDR-Style Internal Bus & Interface Header"]
        INT_HDR["Dual-Row Internal Boundary Header: BD0..BD7, IA0..IA3, CS0..CS3, Strobes, Power"]
        DEC --> INT_HDR
        CTRL --> INT_HDR
        XCVR --> INT_HDR
        LDO_33 --> INT_HDR
        LDO_25 --> INT_HDR
    end

    subgraph HIGHWAY ["4. Front-to-Back 8-Bit Bus Highway"]
        BUS_HW["Longitudinal 8-Bit Buffered Data Bus (BD0..BD7) traversing full card length"]
        INT_HDR --> BUS_HW
    end

    subgraph PROTO ["5. Modular Stripboard Matrix Prototyping Area"]
        MATRIX["Multiple Horizontal Stripboard V1.0 Banks with Interleaved Power Rails"]
        BANK1["Bank 1: Universal Combo DIL-600 with Overlapped DIL-300 (64P / 40P)"]
        BANK2["Bank 2: Dedicated DIL-300 Channel (Up to 40-Pin ICs)"]
        TIE5["Minimum 5 Connected Solder Pads per Pin on Both Pin Rows"]
        BUS_HW --> MATRIX
        INT_HDR --> MATRIX
        MATRIX --- BANK1
        MATRIX --- BANK2
        MATRIX --- TIE5
    end
```

---

## 2. Zone 1: Self-Contained Multi-Rail Power Architecture

To support both power-hungry vintage NMOS/TTL chips (which can easily overload the motherboard's +5V slot traces) and modern low-voltage CMOS ICs (3.3V FPGAs, CPLDs, ARM/ESP microcontrollers, SD cards, and 2.5V FPGA core logic):

```
       ATX Molex 4P (8981)
       ┌─────────────────┐
       │ (1) +12V Yellow │ ─────────────────────────────────► +12V Auxiliary Rail (Motors/DAC)
       │ (2) GND   Black │ ───┐
       │ (3) GND   Black │ ───┴─── Common System GND ──────► 0V Ground Plane & Bus Strips
       │ (4) +5V   Red   │ ───┬─────────────────────────────► +5V Primary Logic Rail
       └─────────────────┘   │
                             ├────► [ U_REG1: LM1117-3.3 ] ──► +3.3V Modern Logic Rail
                             │
                             └────► [ U_REG2: LM1117-2.5 ] ──► +2.5V FPGA Core Logic Rail
```

### 2.1 Power Ingress & Cabling:
- **Primary External Input:** Standard **Molex 8981 4-Pin Right-Angle Header** ($5.08\text{ mm} / 0.200''$ pitch) positioned along the top edge or rear bracket. Plugs directly into a standard ATX HDD/VGA peripheral power extension harness.
- **Power Source Selector (`JP_PWR`):**
  - Option A: **Self-Powered via External Molex** (Recommended for multi-chip or high-current prototypes; isolates motherboard $+5\text{V}$ rail).
  - Option B: **Bus-Powered via ISA Slot** (Pins B3, B29, D16 $+5\text{V}$; convenient for low-power cards).
  - Option C: **Dual-Feed with Schottky Isolation** (ISA slot supplies logic interface; external Molex supplies high-current user matrix).

### 2.2 Low-Voltage Provisions:
- **`+3.3V` Rail:** Sourced by a dedicated TO-220 or SOT-223 Low-Dropout Regulator (`LM1117-3.3` / `AMS1117-3.3`, rated $\ge 800\text{mA} - 1.0\text{A}$) with input/output tantalum/ceramic filter caps. Supplies SD card sockets, Wiznet W5500 SPI modules, 3.3V CPLDs/FPGAs, and level shifters.
- **`+2.5V` Rail:** Sourced by a second LDO (`LM1117-2.5`, rated $\ge 800\text{mA}$) to support core logic voltages of modern programmable devices (e.g. Intel/Altera Cyclone, Xilinx Spartan, Lattice iCE40).
- **Auxiliary Rails:** Direct breakout of ISA $\pm 12\text{V}$ and $-5\text{V}$ lines for analog op-amps, RS-232 transceivers, and audio DACs.

### 2.3 Intra-Footprint Power Distribution & Jumper-Configurable `+V` Rails:
To eliminate messy, long power jumper wires that clutter prototypes, each horizontal DIL bank features **dual internal power tracks running directly inside the DIL footprint channel** (between the two pin rows):
1. **Continuous Central `GND` Bus:** Runs unbroken down the center line of the footprint channel, providing low-impedance ground reference with adjacent solder tie-pads every $100\text{ mil}$.
2. **Configurable Internal `+V` Rail (`+V_BANK`):** Runs parallel to the ground bus inside the footprint.
   - **Crucial Design Rule:** The internal `+V` rail is **NOT** hardwired to any voltage rail on the PCB.
   - **Bank Power Selector (`JP_VCC_BANK1`, `JP_VCC_BANK2`):** A 4-pin header (and 3-way cuttable solder bridge) at the head of each bank allows the designer to select the operating voltage for that specific bank:
     * Position `[1-2]`: **`+5V`** (Standard TTL, NMOS, 5V CMOS microprocessors)
     * Position `[2-3]`: **`+3.3V`** (Modern 3.3V microcontrollers, CPLDs, SD interfaces)
     * Position `[3-4]`: **`+2.5V`** (Low-voltage FPGA core logic)
     * Isolated / Open: Externally supplied variable voltage or isolated battery rail.
   - **Decoupling Under-the-Hood:** Direct plated through-hole tap pairs ($100\text{ mil}$ / $200\text{ mil}$ pitch) allow soldering $100\text{ nF}$ ceramic bypass capacitors directly between `+V` and `GND` inside the IC footprint under the socket, achieving near-zero lead inductance.

---

## 3. Zone 2: Finger Bus Interface & PC-Side Access Control

The card-edge interface conforms strictly to the standard **IBM PC/AT 98-pin** geometry:

```
  ◄── 700 mil ──►◄──────── 3050 mil ────────►◄── 400 mil ──►◄──────── 1700 mil ────────►
  [ REAR TAB ]   [ 8-BIT SECTION: 62 PINS ]   [ KEY NOTCH ]   [ 16-BIT EXT: 36 PINS ]
                 Side A: Component (D0..D7)                   Side C: Component (D8..D15)
                 Side B: Solder (Power/Ctrl)                  Side D: Solder (16-Bit Ctrl)
```

### 3.1 Address & Data Decoding Architecture:
- **Base Address Comparator (`U1`: 74LS688 / 74HCT688):**
  - Compares address lines $A_4 \dots A_9$ (or $A_2 \dots A_9$) against an 8-position DIP switch (`SW1`) with a $10\text{ k}\Omega$ pull-up network (`RN1`).
  - Gated by **`AEN`** (Address Enable, ISA pin A11). When $AEN = 1$ (DMA cycle active), $\overline{G}$ is deasserted, instantly tri-stating the card to eliminate DMA bus collisions.
  - Generates active-low `BASE_MATCH_L` output.
- **Sub-Decoder (`U2`: 74LS138 3-to-8 Decoder):**
  - Driven by lower address bits $A_4, A_5$ (or $A_2, A_3$) and qualified by `BASE_MATCH_L`.
  - Produces **4 independently decoded Chip Select strobes** ($\overline{CS_0}, \overline{CS_1}, \overline{CS_2}, \overline{CS_3}$).
- **Bidirectional Data Bus Isolation (`U3`: 74LS245 / 74HCT245):**
  - Isolates PC data bus $D_0 \dots D_7$ from the onboard internal data bus $BD_0 \dots BD_7$.
  - Direction (`DIR`) driven by $\overline{\text{IOR}}$. Read cycles drive data *to* the PC; write cycles drive data *from* the PC.
  - Output Enable ($\overline{\text{OE}}$) driven by `BASE_MATCH_L`. The board **never drives the host bus** unless an onboard register is being actively read!

### 3.2 Access, Timing & Wait-State Control:
- **Read/Write Strobes:** Direct buffering of active-low $\overline{\text{IOR}}$ (I/O Read), $\overline{\text{IOW}}$ (I/O Write), $\overline{\text{MEMR}}$ (Memory Read), and $\overline{\text{MEMW}}$ (Memory Write).
- **Address Latching (`BALE` - Bus Address Latch Enable):** Accessible at breakout and internal bus to trigger transparent address latches (74LS373 / 74LS573) while addresses are valid.
- **Wait-State Injection (`IO_CH_RDY`):** Active-high open-collector line. Prototyped circuits (microcontrollers, slow SPI/I2C chips) can pull `IO_CH_RDY` LOW to insert CPU wait states until ready.
- **Zero Wait State Speedup (`/NOWS`):** Active-low line to terminate bus cycles early for high-speed SRAM or fast logic.
- **Bus Error / NMI (`/IO_CH_CHK`):** Open-collector pull-down to assert a system Non-Maskable Interrupt on hardware parity or fault conditions.
- **Clocks & Reset:** `BCLK` ($4.77\text{ MHz} \sim 8.33\text{ MHz}$), `OSC` ($14.31818\text{ MHz}$ color burst), and `RESET_DRV` (active-high system reset).

---

## 4. Zone 3: Internal Interface (JDR-Style Internal Bus / Edge Header)

To mirror the clean modular separation found on classic development systems (like JDR Microdevices PR-series), the interface between the PC bus decoder and the user prototyping matrix is consolidated into a **standardized dual-row internal header (`J_INT_BUS`)**:

```
       J_INT_BUS (2x17 Header — 34 Pins, 100 mil Pitch)
       ┌───────────────────────┬───────────────────────┐
       │ Pin  1: GND           │ Pin  2: GND           │
       │ Pin  3: +5V Primary   │ Pin  4: +5V Primary   │
       │ Pin  5: +3.3V Rail    │ Pin  6: +2.5V Rail    │
       │ Pin  7: BD0 (Data 0)  │ Pin  8: BD1 (Data 1)  │
       │ Pin  9: BD2 (Data 2)  │ Pin 10: BD3 (Data 3)  │
       │ Pin 11: BD4 (Data 4)  │ Pin 12: BD5 (Data 5)  │
       │ Pin 13: BD6 (Data 6)  │ Pin 14: BD7 (Data 7)  │
       │ Pin 15: IA0 (Addr 0)  │ Pin 16: IA1 (Addr 1)  │
       │ Pin 17: IA2 (Addr 2)  │ Pin 18: IA3 (Addr 3)  │
       │ Pin 19: /CS0 (Dev 0)  │ Pin 20: /CS1 (Dev 1)  │
       │ Pin 21: /CS2 (Dev 2)  │ Pin 22: /CS3 (Dev 3)  │
       │ Pin 23: /IRD (Buffered│ Pin 24: /IWR (Buffered│
       │ Pin 25: BALE (Latch)  │ Pin 26: IRST (Reset)  │
       │ Pin 27: IO_CH_RDY     │ Pin 28: /NOWS         │
       │ Pin 29: IRQ_SEL       │ Pin 30: DRQ_SEL       │
       │ Pin 31: +12V Aux      │ Pin 32: -12V Aux      │
       │ Pin 33: GND           │ Pin 34: GND           │
       └───────────────────────┴───────────────────────┘
```

### 4.1 Interface Attributes:
- **4 Internal Address Lines ($IA_0, IA_1, IA_2, IA_3$):** Pass raw or latched lower address lines directly into the prototyping matrix, granting **up to 16 byte-level registers** per Chip Select!
- **4 Decoded Chip Selects ($\overline{CS_0}, \overline{CS_1}, \overline{CS_2}, \overline{CS_3}$):** Enable 4 distinct peripheral chips (e.g. CS0 = UART, CS1 = PPI, CS2 = Sound Generator, CS3 = ATmega MCU).
- **Complete Galvanic Separation:** User wiring in the prototyping area connects *only* to buffered internal nets ($BD_n$, $IA_n$, $/CS_n$, $/IRD$, $/IWR$), safeguarding the PC motherboard from accidental shorts.

---

## 5. Zone 4: Front-to-Back 8-Bit Bus Highway

Running horizontally along the upper boundary of the prototyping field is a **continuous 8-bit bus strip (Bus Highway)**:

```
  Rear Bracket                                                     Front Card Guide
  ◄──────────────────────────── 8500 mil (215.9 mm) ─────────────────────────────►
  ═══════════════════════════════════════════════════════════════════════════════
  [ BD7 ] ─── Heavy 20 mil Copper Track with 100 mil Tapped Solder Vias ─────────
  [ BD6 ] ───────────────────────────────────────────────────────────────────────
  [ BD5 ] ───────────────────────────────────────────────────────────────────────
  [ BD4 ] ───────────────────────────────────────────────────────────────────────
  [ BD3 ] ───────────────────────────────────────────────────────────────────────
  [ BD2 ] ───────────────────────────────────────────────────────────────────────
  [ BD1 ] ───────────────────────────────────────────────────────────────────────
  [ BD0 ] ───────────────────────────────────────────────────────────────────────
  ═══════════════════════════════════════════════════════════════════════════════
```

### 5.1 Highway Functionality:
- Provides low-impedance, parallel access to all 8 buffered data lines across the entire length of the expansion card.
- Allows tapping data connections at any point with minimal wire lengths, preventing "rat's nest" jumpers and preserving fast rise/fall times.

---

## 6. Zone 5: Modular Prototyping Area & Bank 1 Combo DIL-600 / DIL-300 Overlapped Topology

The prototyping field replicates the proven topological layout of **Custom Stripboard Rev 1.0** across multiple horizontal banks, featuring a **Universal Combo DIL-600 / Overlapped DIL-300 hybrid socket architecture** in Bank 1:

```
            5 Tie Pads (Top Strip)         Intra-Socket Footprint Channel (Y = 1000..1600 mil)        5 Tie Pads (Bottom Strip)
          ┌─────────────────────────┐     ┌──────────────────────────────────────────────────┐     ┌─────────────────────────┐
Column C: │ (1)   (2)   (3)   (4)   │ ─── │ [Row 1: DIL-600/300 Top Pin]                     │     │                         │
          └─────────────────────────┘     │  │                                               │     │                         │
                                          │  ├─ (+V_BANK1 Rail @ Y=1100 mil)                 │     │                         │
                                          │  ├─ (GND Centerline Rail @ Y=1200 mil)           │     │                         │
                                          │  │                                               │     │                         │
                                          │ [Row 2: Overlapped DIL-300 Bottom Pin (300 mil)] │     │                         │
                                          │  │ (Connected via bottom copper trace to Row 3)   │     │                         │
                                          │  │                                               │     │                         │
                                          │ [Row 3: DIL-600 Bottom Pin (600 mil)] ───────────┼──── │ (1)   (2)   (3)   (4)   │
                                          └──────────────────────────────────────────────────┘     └─────────────────────────┘
```

### 6.1 Bank 1 Combo Architecture (DIL-600 Overlapped by DIL-300):
- **Row 1 (Outer Top Pin Row @ $Y = 1000\,\text{mil}$):**
  - Accepts Pin $1 \dots N$ for both **DIL-600** (64-pin, 48-pin, 40-pin) and **DIL-300** (40-pin, 28-pin, 24-pin, 20-pin, 16-pin, 14-pin).
  - Connects to the **Top 5-pad tie strip** ($Y = 500 \dots 900\,\text{mil}$) in each column.
- **Row 2 (Intermediate Overlapped Pin Row @ $Y = 1300\,\text{mil}$):**
  - Exactly **$300\,\text{mil}$ pitch ($0.300''$)** from Row 1.
  - Accepts Pin $N+1 \dots 2N$ when any standard **DIL-300 IC** is inserted into Bank 1.
  - **Internal Copper Bridge:** Each pin of Row 2 is connected directly on the bottom solder layer to Row 3 ($Y = 1600\,\text{mil}$).
- **Row 3 (Outer Bottom Pin Row @ $Y = 1600\,\text{mil}$):**
  - Exactly **$600\,\text{mil}$ pitch ($0.600''$)** from Row 1.
  - Accepts Pin $N+1 \dots 2N$ when a wide **DIL-600 IC** (Motorola 68000, 8086, 27C040, high-density SRAM) is inserted.
  - Connects directly to the **Bottom 5-pad tie strip** ($Y = 1700 \dots 2100\,\text{mil}$) in each column.
- **Universal Dual-Width Benefit:**
  - When a **DIL-600 IC** is plugged: Row 1 pins route to the Top 5-pad strip; Row 3 pins route to the Bottom 5-pad strip (Row 2 sits unpopulated inside the cavity).
  - When a **DIL-300 IC** is plugged: Row 1 pins route to the Top 5-pad strip; Row 2 pins route automatically through the bottom bridge to Row 3 and into the **Bottom 5-pad strip**!
  - **Both DIL-600 and DIL-300 enjoy full 5-pad side connections on both pin rows without sacrificing a single prototyping pad!**

### 6.2 Intra-Footprint Power Routing & Under-the-Socket Decoupling:
- **`+V_BANK1` Rail ($Y = 1100\,\text{mil}$):** Continuous heavy copper rail running inside the footprint, selectable via 4-pin header `JP_VCC_BANK1` (+5V, +3.3V, +2.5V, isolated).
- **`GND` Centerline Rail ($Y = 1200\,\text{mil}$):** Low-impedance ground plane strip running directly between Row 1 and Row 2.
- **Under-the-Hood Bypass Capacitors:** Standard $100\,\text{mil}$ tap spacing allows soldering $100\text{ nF}$ ceramic decoupling capacitors directly under the socket between `+V` and `GND`.

### 6.3 Bank 2 Dedicated DIL-300 Prototyping Bank:
- Accommodates standard 14, 16, 20, 24, 28, and 40-pin DIP ICs.
- Features top and bottom 5-pad tie clusters and its own independent `JP_VCC_BANK2` power rail selector (+5V, +3.3V, +2.5V, isolated).

---

## 7. Address Mapping & Register Space Schedule

With **4 Decoded Chip Selects ($\overline{CS_0} \dots \overline{CS_3}$)** and **4 Internal Address Lines ($IA_0 \dots IA_3$)**, the card provides a structured **64-byte I/O window**:

| Decoded Strobe | Internal Address Span ($IA_3 \dots IA_0$) | Sub-Window Size | Typical Target Device Application |
| :---: | :---: | :---: | :--- |
| **$\overline{CS_0}$** | `Base + 0x00` $\dots$ `Base + 0x0F` | **16 Bytes** | **Device 0:** 16550 High-Speed Serial UART / COM Controller (8 registers) |
| **$\overline{CS_1}$** | `Base + 0x10` $\dots$ `Base + 0x1F` | **16 Bytes** | **Device 1:** 82C55 Parallel Peripheral Interface (Ports A, B, C, Control) |
| **$\overline{CS_2}$** | `Base + 0x20` $\dots$ `Base + 0x2F` | **16 Bytes** | **Device 2:** Sound Generator (OPL2 / YM3812 or SN76489 / AY-3-8910) |
| **$\overline{CS_3}$** | `Base + 0x30` $\dots$ `Base + 0x3F` | **16 Bytes** | **Device 3:** Onboard ATmega328P Firmware Interface / Command Mailbox |

### Standard Base Address Presets (via DIP-8 Switch):
- **`0x280`:** Standard Prototype Base #1 (`0x280` – `0x2BF`, 64 bytes)
- **`0x300`:** Default Prototype Base #2 (`0x300` – `0x33F`, 64 bytes)
- **`0x380`:** Alternate Base (`0x380` – `0x3BF`, 64 bytes)

---

## 8. Summary of Main Board Zones & Dimensional Layout

```
  0,0 ───────────────────────────────────────────────────────────────────────────── 8500,0 mil
  │ [ REAR BRACKET AREA ]                                [ FRONT CARD RETENTION ] │
  │ DB25 / DB37 D-Sub    ZONE 1: POWER BAY               ZONE 4: BUS HIGHWAY      │
  │ IDC-34 Ribbon        ATX Molex 4P (8981) + SATA      [BD7..BD0 Copper Bus]    │
  │ M3 Mounting Hole     +3.3V LDO & +2.5V LDO Regulators                         │
  │                      Decoupling Bulk Capacitors                               │
  │ ───────────────────────────────────────────────────────────────────────────── │
  │ ZONE 3: INTERNAL BUS HEADER (J_INT_BUS)                                       │
  │ [ 34-Pin Dual Row: BD0..7, IA0..3, CS0..3, /IRD, /IWR, BALE, RDY, PWR ]      │
  │ ───────────────────────────────────────────────────────────────────────────── │
  │ ZONE 5: MODULAR STRIPBOARD PROTOTYPING MATRIX                                 │
  │ ┌───────────────────────────────────────────────────────────────────────────┐ │
  │ │ BANK 1: DIL-600 CHANNEL (64-PIN 68000/8086/EPROM) + 5 SIDE PADS PER PIN   │ │
  │ ├───────────────────────────────────────────────────────────────────────────┤ │
  │ │ INTERLEAVED POWER RAILS (+5V, +3.3V, +2.5V, GND)                          │ │
  │ ├───────────────────────────────────────────────────────────────────────────┤ │
  │ │ BANK 2: DIL-300 CHANNEL (40-PIN 6502/Z80/ATmega/8255) + 5 SIDE PADS/PIN   │ │
  │ └───────────────────────────────────────────────────────────────────────────┘ │
  │ ───────────────────────────────────────────────────────────────────────────── │
  │ ZONE 2: PC-SIDE FINGER BUS INTERFACE & DECODING                               │
  │ 74LS688 Comparator + DIP-8 Switch + 74LS138 Decoder + Dual 74LS245 Buffers    │
  │ Full 98-Pin Signal Breakout Test Points (BRK_A, BRK_B, BRK_C, BRK_D)          │
  │ ──────┬──────────────────────┬───────────────┬────────────────────────┬────── │
  │       │ 62-PIN XT BUS TAB    │ 400 MIL NOTCH │ 36-PIN AT BUS TAB      │       │
  └───────┴──────────────────────┴───────────────┴────────────────────────┴───────┘
```
