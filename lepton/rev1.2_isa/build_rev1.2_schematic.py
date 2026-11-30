#!/usr/bin/env python3
"""
build_rev1.2_schematic.py
Procedurally generates the Lepton-EDA schematic (.sch) for:
Stripboard Rev 1.2 — 16-Bit ISA Prototyping Platform (JDR-PR10 Heritage).
"""

import os
import subprocess

def build_schematic(out_path):
    lines = [
        "v 20220529 2",
        "# ---------------- TITLE BLOCK ----------------",
        "C 34000 0 1 0 0 title-B.sym",
        "{",
        "T 44200 1000 12 14 1 1 0 0 1",
        "title=STRIPBOARD REV 1.2 - 16-BIT ISA PROTO PLATFORM",
        "T 44600 700 9 10 1 1 0 0 1",
        "author=Frederico C Wilhelms (JDR-PR10 Heritage)",
        "T 48500 450 8 8 1 1 0 0 1",
        "date=November 2026",
        "}",
        "# ---------------- 1. ISA 8-BIT EDGE CONNECTOR (J1 - 62 PINS) ----------------",
        "C 4000 12000 1 0 0 isa_edge_62p.sym",
        "{",
        "T 4300 20500 8 12 1 1 0 0 1",
        "refdes=J1",
        "T 4300 20700 5 10 0 0 0 0 1",
        "device=ISA_EDGE_62P",
        "}",
        "# ---------------- 2. ISA 16-BIT EXTENSION (J2 - 36 PINS) ----------------",
        "C 10500 15250 1 0 0 isa_edge_36p.sym",
        "{",
        "T 10800 20500 8 12 1 1 0 0 1",
        "refdes=J2",
        "T 10800 20700 5 10 0 0 0 0 1",
        "device=ISA_EDGE_36P",
        "}",
        "# ---------------- 3. I/O ADDRESS COMPARATOR (U1 - 74LS688) ----------------",
        "C 17000 13500 1 0 0 74ls688_dip20.sym",
        "{",
        "T 17300 17500 8 12 1 1 0 0 1",
        "refdes=U1",
        "T 17300 17700 5 10 0 0 0 0 1",
        "device=74LS688",
        "}",
        "# ---------------- 4. 8-POSITION BASE ADDRESS DIP SWITCH (SW1) ----------------",
        "C 22500 14100 1 0 0 dip_switch_8p.sym",
        "{",
        "T 22800 17500 8 12 1 1 0 0 1",
        "refdes=SW1",
        "T 22800 17700 5 10 0 0 0 0 1",
        "device=DIP_SW8",
        "}",
        "# ---------------- 5. PULL-UP RESISTOR NETWORK (RN1 - 9-SIP 10K) ----------------",
        "C 26000 14100 1 0 0 resistor_network_sip9.sym",
        "{",
        "T 26300 17500 8 12 1 1 0 0 1",
        "refdes=RN1",
        "T 26300 17700 5 10 0 0 0 0 1",
        "device=10K_SIP9",
        "}",
        "# ---------------- 6. SUB-DECODER / CHIP-SELECT (U2 - 74LS138) ----------------",
        "C 17000 8000 1 0 0 74ls138_dip16.sym",
        "{",
        "T 17300 11500 8 12 1 1 0 0 1",
        "refdes=U2",
        "T 17300 11700 5 10 0 0 0 0 1",
        "device=74LS138",
        "}",
        "# ---------------- 7. DATA BUS TRANSCEIVER LOW (U3 - 74LS245 D0..D7) ----------------",
        "C 24000 8000 1 0 0 74ls245_dip20.sym",
        "{",
        "T 24300 12000 8 12 1 1 0 0 1",
        "refdes=U3",
        "T 24300 12200 5 10 0 0 0 0 1",
        "device=74LS245",
        "}",
        "# ---------------- 8. DATA BUS TRANSCEIVER HIGH (U4 - 74LS245 D8..D15) ----------------",
        "C 30000 8000 1 0 0 74ls245_dip20.sym",
        "{",
        "T 30300 12000 8 12 1 1 0 0 1",
        "refdes=U4",
        "T 30300 12200 5 10 0 0 0 0 1",
        "device=74LS245",
        "}",
        "# ---------------- 9. PROGRAMMABLE LOGIC SOCKET (U5 - PAL16L8/GAL16V8) ----------------",
        "C 36000 8000 1 0 0 pal_gal_dip20.sym",
        "{",
        "T 36300 12000 8 12 1 1 0 0 1",
        "refdes=U5",
        "T 36300 12200 5 10 0 0 0 0 1",
        "device=GAL16V8",
        "}",
    ]

    # Interconnecting Nets:
    # 1. Net: AEN from J1 pin A11 (6500, 17250) to U1 pin 1 /G (17000, 16800)
    lines.extend([
        "N 6500 17250 17000 16800 4",
        "{",
        "T 11000 17100 5 10 1 1 0 0 1",
        "netname=AEN",
        "}"
    ])

    # 2. Net: BASE_MATCH from U1 pin 19 /P=Q (19100, 16500) to U2 pin 4 /G2A (17000, 9500)
    lines.extend([
        "N 19100 16500 19100 12500 4",
        "N 19100 12500 16500 12500 4",
        "N 16500 12500 16500 9500 4",
        "N 16500 9500 17000 9500 4",
        "{",
        "T 17200 12600 5 10 1 1 0 0 1",
        "netname=BASE_IO_MATCH_L",
        "}"
    ])

    # 3. Comparator lines P0..P7 from ISA address lines A2..A9
    # U1 pins P0..P7: Y = 16500, 16200, 15900, 15600, 15300, 15000, 14700, 14400
    p_pins = [16500, 16200, 15900, 15600, 15300, 15000, 14700, 14400]
    for idx, py in enumerate(p_pins):
        aname = f"A{idx + 2}"
        lines.extend([
            f"N 16000 {py} 17000 {py} 4",
            "{",
            f"T 16100 {py + 50} 5 8 1 1 0 0 1",
            f"netname={aname}",
            "}"
        ])

    # 4. DIP Switch to Comparator Q0..Q7
    # U1 right side pins Q0..Q7: Y = 16200, 15900, 15600, 15300, 15000, 14700, 14400, 14100
    q_pins = [16200, 15900, 15600, 15300, 15000, 14700, 14400, 14100]
    sw_left_y = [16800 - i*300 for i in range(8)]
    for idx in range(8):
        qy = q_pins[idx]
        swy = sw_left_y[idx]
        lines.extend([
            f"N 19100 {qy} 20500 {qy} 4",
            f"N 20500 {qy} 20500 {swy} 4",
            f"N 20500 {swy} 22500 {swy} 4",
            "{",
            f"T 20600 {swy + 50} 5 8 1 1 0 0 1",
            f"netname=ADDR_SEL{idx}",
            "}"
        ])

    # 5. Data bus buffering:
    # Transceiver U3 DIR from /IOR (J1 pin B14: 3700, 16500)
    lines.extend([
        "N 23000 11700 24000 11700 4",
        "{",
        "T 23100 11750 5 8 1 1 0 0 1",
        "netname=IOR_L",
        "}",
        # /OE from BASE_IO_MATCH_L
        "N 26100 11400 27000 11400 4",
        "{",
        "T 26200 11450 5 8 1 1 0 0 1",
        "netname=BASE_IO_MATCH_L",
        "}"
    ])

    # 6. Decoded Chip Select outputs Y0..Y7 from U2 (74LS138)
    y_pins = [10400, 10100, 9800, 9500, 9200, 8900, 8600, 8300]
    for idx, yy in enumerate(y_pins):
        cs_name = f"DEV_CS{idx}_L"
        lines.extend([
            f"N 18900 {yy} 20000 {yy} 4",
            "{",
            f"T 19100 {yy + 50} 5 8 1 1 0 0 1",
            f"netname={cs_name}",
            "}"
        ])

    non_empty = [line for line in lines if line.strip()]
    with open(out_path, "w") as f:
        f.write("\n".join(non_empty) + "\n")
    print(f"Generated {out_path}")

if __name__ == "__main__":
    out_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "stripboard_rev1.2_isa.sch"))
    build_schematic(out_file)
