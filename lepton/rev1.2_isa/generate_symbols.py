#!/usr/bin/env python3
"""
generate_symbols.py
Generates Lepton-EDA symbol files (.sym) for the 16-Bit ISA Prototyping Platform (Rev 1.2):
- isa_edge_62p.sym (8-bit section: 31 pins Side A, 31 pins Side B)
- isa_edge_36p.sym (16-bit AT extension: 18 pins Side C, 18 pins Side D)
- 74ls688_dip20.sym (8-Bit Identity Comparator)
- 74ls138_dip16.sym (3-to-8 Line Decoder)
- 74ls245_dip20.sym (Octal Bus Transceiver)
- dip_switch_8p.sym (8-Position DIP Switch)
- resistor_network_sip9.sym (9-Pin Bussed Resistor Network)
- pal_gal_dip20.sym (PAL16L8 / GAL16V8 PLD)
"""

import os

def make_box_sym(filename, refdes, device, footprint, title, left_pins, right_pins, width=2400, pin_spacing=300):
    """
    left_pins: list of (pinnum, pinlabel, pintype)
    right_pins: list of (pinnum, pinlabel, pintype)
    """
    max_pins = max(len(left_pins), len(right_pins))
    height = (max_pins + 2) * pin_spacing

    lines = [
        "v 20220529 2",
        f"T 300 {height + 300} 8 10 1 1 0 0 1",
        f"refdes={refdes}",
        f"T 300 {height + 150} 5 10 0 0 0 0 1",
        f"device={device}",
        f"T 300 {height} 5 10 0 0 0 0 1",
        f"footprint={footprint}",
        f"T 300 {height - 150} 9 10 1 0 0 0 1",
        f"{title}",
        # Main rectangle
        f"B 300 0 {width} {height} 3 0 0 0 -1 -1"
    ]

    # Left pins: from top to bottom
    for i, (pnum, plabel, ptype) in enumerate(left_pins):
        py = height - (i + 1) * pin_spacing
        lines.append(f"P 0 {py} 300 {py} 1 0 0")
        lines.append("{")
        lines.append(f"T 100 {py + 50} 5 8 1 1 0 0 1")
        lines.append(f"pinnumber={pnum}")
        lines.append(f"T 100 {py - 50} 5 8 0 1 0 2 1")
        lines.append(f"pinseq={pnum}")
        lines.append(f"T 350 {py - 30} 9 8 1 0 0 0 1")
        lines.append(f"pinlabel={plabel}")
        lines.append(f"T 100 {py - 100} 5 8 0 1 0 2 1")
        lines.append(f"pintype={ptype}")
        lines.append("}")

    # Right pins: from top to bottom
    for i, (pnum, plabel, ptype) in enumerate(right_pins):
        py = height - (i + 1) * pin_spacing
        rx = 300 + width
        lines.append(f"P {rx + 300} {py} {rx} {py} 1 0 0")
        lines.append("{")
        lines.append(f"T {rx + 100} {py + 50} 5 8 1 1 0 0 1")
        lines.append(f"pinnumber={pnum}")
        lines.append(f"T {rx + 100} {py - 50} 5 8 0 1 0 2 1")
        lines.append(f"pinseq={pnum}")
        lines.append(f"T {rx - 50} {py - 30} 9 8 1 2 0 0 1")
        lines.append(f"pinlabel={plabel}")
        lines.append(f"T {rx + 100} {py - 100} 5 8 0 1 0 2 1")
        lines.append(f"pintype={ptype}")
        lines.append("}")

    with open(filename, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Generated {filename}")

def main():
    sym_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../symbols"))
    os.makedirs(sym_dir, exist_ok=True)

    # 1. 74LS688 8-Bit Identity Comparator (DIP20)
    left_688 = [
        ("1", "/G", "in"),
        ("2", "P0", "in"),
        ("4", "P1", "in"),
        ("6", "P2", "in"),
        ("8", "P3", "in"),
        ("11", "P4", "in"),
        ("13", "P5", "in"),
        ("15", "P6", "in"),
        ("17", "P7", "in"),
        ("10", "GND", "pwr"),
    ]
    right_688 = [
        ("20", "VCC", "pwr"),
        ("19", "/P=Q", "out"),
        ("3", "Q0", "in"),
        ("5", "Q1", "in"),
        ("7", "Q2", "in"),
        ("9", "Q3", "in"),
        ("12", "Q4", "in"),
        ("14", "Q5", "in"),
        ("16", "Q6", "in"),
        ("18", "Q7", "in"),
    ]
    make_box_sym(os.path.join(sym_dir, "74ls688_dip20.sym"), "U?", "74LS688", "DIP20", "74LS688 8-BIT COMPARATOR", left_688, right_688, width=1800)

    # 2. 74LS138 3-to-8 Line Decoder (DIP16)
    left_138 = [
        ("1", "A", "in"),
        ("2", "B", "in"),
        ("3", "C", "in"),
        ("4", "/G2A", "in"),
        ("5", "/G2B", "in"),
        ("6", "G1", "in"),
        ("8", "GND", "pwr"),
    ]
    right_138 = [
        ("16", "VCC", "pwr"),
        ("15", "/Y0", "out"),
        ("14", "/Y1", "out"),
        ("13", "/Y2", "out"),
        ("12", "/Y3", "out"),
        ("11", "/Y4", "out"),
        ("10", "/Y5", "out"),
        ("9", "/Y6", "out"),
        ("7", "/Y7", "out"),
    ]
    make_box_sym(os.path.join(sym_dir, "74ls138_dip16.sym"), "U?", "74LS138", "DIP16", "74LS138 3-TO-8 DECODER", left_138, right_138, width=1600)

    # 3. 74LS245 Octal Bus Transceiver (DIP20)
    left_245 = [
        ("1", "DIR", "in"),
        ("2", "A0", "io"),
        ("3", "A1", "io"),
        ("4", "A2", "io"),
        ("5", "A3", "io"),
        ("6", "A4", "io"),
        ("7", "A5", "io"),
        ("8", "A6", "io"),
        ("9", "A7", "io"),
        ("10", "GND", "pwr"),
    ]
    right_245 = [
        ("20", "VCC", "pwr"),
        ("19", "/OE", "in"),
        ("18", "B0", "io"),
        ("17", "B1", "io"),
        ("16", "B2", "io"),
        ("15", "B3", "io"),
        ("14", "B4", "io"),
        ("13", "B5", "io"),
        ("12", "B6", "io"),
        ("11", "B7", "io"),
    ]
    make_box_sym(os.path.join(sym_dir, "74ls245_dip20.sym"), "U?", "74LS245", "DIP20", "74LS245 BUS TRANSCEIVER", left_245, right_245, width=1800)

    # 4. 8-Position DIP Switch (DIP16)
    left_sw = [(str(i), f"SW{i}A", "pas") for i in range(1, 9)]
    right_sw = [(str(17 - i), f"SW{i}B", "pas") for i in range(1, 9)]
    make_box_sym(os.path.join(sym_dir, "dip_switch_8p.sym"), "SW?", "DIP_SW8", "DIP16", "8-POSITION DIP SWITCH", left_sw, right_sw, width=1400)

    # 5. Resistor Network 9-Pin Bussed (SIP9)
    left_rn = [("1", "COM", "pwr")]
    right_rn = [(str(i), f"R{i-1}", "pas") for i in range(2, 10)]
    make_box_sym(os.path.join(sym_dir, "resistor_network_sip9.sym"), "RN?", "RN_BUS_8R", "SIP9", "SIP-9 BUSSED RESISTOR NET", left_rn, right_rn, width=1400)

    # 6. PAL16L8 / GAL16V8 PLD (DIP20)
    left_pal = [
        ("1", "I1/CLK", "in"),
        ("2", "I2", "in"),
        ("3", "I3", "in"),
        ("4", "I4", "in"),
        ("5", "I5", "in"),
        ("6", "I6", "in"),
        ("7", "I7", "in"),
        ("8", "I8", "in"),
        ("9", "I9", "in"),
        ("10", "GND", "pwr"),
    ]
    right_pal = [
        ("20", "VCC", "pwr"),
        ("19", "IO8", "io"),
        ("18", "IO7", "io"),
        ("17", "IO6", "io"),
        ("16", "IO5", "io"),
        ("15", "IO4", "io"),
        ("14", "IO3", "io"),
        ("13", "IO2", "io"),
        ("12", "IO1", "io"),
        ("11", "I10//OE", "in"),
    ]
    make_box_sym(os.path.join(sym_dir, "pal_gal_dip20.sym"), "U?", "GAL16V8", "DIP20", "PAL16L8 / GAL16V8 PLD", left_pal, right_pal, width=1800)

    # 7. ISA Edge 62-Pin (XT / 8-Bit Section: 31 pins Side B, 31 pins Side A)
    # Side B is Solder side, Side A is Component side
    left_62 = [
        ("B1", "GND", "pwr"),
        ("B2", "RESET_DRV", "out"),
        ("B3", "+5V", "pwr"),
        ("B4", "IRQ2/9", "in"),
        ("B5", "-5V", "pwr"),
        ("B6", "DRQ2", "in"),
        ("B7", "-12V", "pwr"),
        ("B8", "/NOWS", "out"),
        ("B9", "+12V", "pwr"),
        ("B10", "GND", "pwr"),
        ("B11", "/SMEMW", "out"),
        ("B12", "/SMEMR", "out"),
        ("B13", "/IOW", "out"),
        ("B14", "/IOR", "out"),
        ("B15", "/DACK3", "out"),
        ("B16", "DRQ3", "in"),
        ("B17", "/DACK1", "out"),
        ("B18", "DRQ1", "in"),
        ("B19", "/REFRESH", "io"),
        ("B20", "BCLK", "out"),
        ("B21", "IRQ7", "in"),
        ("B22", "IRQ6", "in"),
        ("B23", "IRQ5", "in"),
        ("B24", "IRQ4", "in"),
        ("B25", "IRQ3", "in"),
        ("B26", "/DACK2", "out"),
        ("B27", "TC", "out"),
        ("B28", "BALE", "out"),
        ("B29", "+5V", "pwr"),
        ("B30", "OSC_14M", "out"),
        ("B31", "GND", "pwr"),
    ]
    right_62 = [
        ("A1", "/IOCHK", "in"),
        ("A2", "D7", "io"),
        ("A3", "D6", "io"),
        ("A4", "D5", "io"),
        ("A5", "D4", "io"),
        ("A6", "D3", "io"),
        ("A7", "D2", "io"),
        ("A8", "D1", "io"),
        ("A9", "D0", "io"),
        ("A10", "IO_CH_RDY", "in"),
        ("A11", "AEN", "out"),
        ("A12", "A19", "out"),
        ("A13", "A18", "out"),
        ("A14", "A17", "out"),
        ("A15", "A16", "out"),
        ("A16", "A15", "out"),
        ("A17", "A14", "out"),
        ("A18", "A13", "out"),
        ("A19", "A12", "out"),
        ("A20", "A11", "out"),
        ("A21", "A10", "out"),
        ("A22", "A9", "out"),
        ("A23", "A8", "out"),
        ("A24", "A7", "out"),
        ("A25", "A6", "out"),
        ("A26", "A5", "out"),
        ("A27", "A4", "out"),
        ("A28", "A3", "out"),
        ("A29", "A2", "out"),
        ("A30", "A1", "out"),
        ("A31", "A0", "out"),
    ]
    make_box_sym(os.path.join(sym_dir, "isa_edge_62p.sym"), "J?", "ISA_EDGE_62P", "ISA_62P", "ISA 8-BIT CONNECTOR (62-PIN)", left_62, right_62, width=2200, pin_spacing=250)

    # 8. ISA Edge 36-Pin (AT / 16-Bit Extension: 18 pins Side D, 18 pins Side C)
    left_36 = [
        ("D1", "/MEMCS16", "in"),
        ("D2", "/IOCS16", "in"),
        ("D3", "IRQ10", "in"),
        ("D4", "IRQ11", "in"),
        ("D5", "IRQ12", "in"),
        ("D6", "IRQ15", "in"),
        ("D7", "IRQ14", "in"),
        ("D8", "/DACK0", "out"),
        ("D9", "DRQ0", "in"),
        ("D10", "/DACK5", "out"),
        ("D11", "DRQ5", "in"),
        ("D12", "/DACK6", "out"),
        ("D13", "DRQ6", "in"),
        ("D14", "/DACK7", "out"),
        ("D15", "DRQ7", "in"),
        ("D16", "+5V", "pwr"),
        ("D17", "/MASTER", "in"),
        ("D18", "GND", "pwr"),
    ]
    right_36 = [
        ("C1", "/SBHE", "out"),
        ("C2", "LA23", "out"),
        ("C3", "LA22", "out"),
        ("C4", "LA21", "out"),
        ("C5", "LA20", "out"),
        ("C6", "LA19", "out"),
        ("C7", "LA18", "out"),
        ("C8", "LA17", "out"),
        ("C9", "/MEMR", "out"),
        ("C10", "/MEMW", "out"),
        ("C11", "D8", "io"),
        ("C12", "D9", "io"),
        ("C13", "D10", "io"),
        ("C14", "D11", "io"),
        ("C15", "D12", "io"),
        ("C16", "D13", "io"),
        ("C17", "D14", "io"),
        ("C18", "D15", "io"),
    ]
    make_box_sym(os.path.join(sym_dir, "isa_edge_36p.sym"), "J?", "ISA_EDGE_36P", "ISA_36P", "ISA 16-BIT EXTENSION (36-PIN)", left_36, right_36, width=2200, pin_spacing=250)

if __name__ == "__main__":
    main()
