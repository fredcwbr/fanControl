#!/usr/bin/env python3
"""
layout_isa_rev1.2.py
Parametric layout synthesizer for:
Stripboard Rev 1.2 — 16-Bit ISA Prototyping Platform
(JDR-PR10, IBM AT 1984, TexElec & profdc9/ISACard Heritage).

Features:
- Bank 1: Universal Combo DIL-600 / DIL-300 Overlapped Prototyping Bank
  * Row 1 (Outer Top): DIL-600 & DIL-300 Pin 1..N (Y = 1000 mil)
  * Row 2 (Intermediate Overlapped): DIL-300 Pin 2N..N+1 (Y = 1300 mil, 300 mil pitch)
  * Row 3 (Outer Bottom): DIL-600 Pin 2N..N+1 (Y = 1600 mil, 600 mil pitch)
  * Row 2 is bridged to Row 3 via bottom copper traces -> Both DIL-600 and DIL-300
    enjoy full 5-pad side connections on both pin rows!
  * Intra-footprint power: Jumper-selectable +V_BANK1 (Y = 1100 mil) & continuous GND (Y = 1200 mil)
- Bank 2: DIL-300 Prototyping Bank with 5 tie pads per pin & internal +V_BANK2 / GND rails
- Zone 1: Self-Contained Multi-Rail Power Bay (ATX Molex 4P, +3.3V LDO, +2.5V LDO)
- Zone 2: PC-Side Finger Bus Interface & Decoders (74LS688, DIP-8, 74LS138, Dual 74LS245, GAL, ATmega328P)
- Zone 3: JDR-Style Internal Bus Header (J_INT_BUS, 34-pin 2x17 dual row)
- Zone 4: Front-to-Back 8-Bit Bus Highway (BD0..BD7) traversing full card length
"""

import os
import subprocess

def generate_board(pcb_path, length_mil, is_full_length=False, is_compact=False):
    w = length_mil
    h = 4520.0
    h_body = 4200.0

    elements = []
    bottom_lines = []
    top_lines = []
    outline_lines = []
    silk_lines = []
    silk_texts = []

    def dip_ic(ref, dev, x, y, num_pins, width_mil=300.0, pitch_mil=100.0):
        half = num_pins // 2
        res = [f'Element["" "DIP{num_pins}" "{ref}" "{dev}" {x:.2f}mil {y:.2f}mil 25.00mil -35.00mil 0 60 ""]', "("]
        for i in range(1, half + 1):
            py = (i - 1) * pitch_mil
            flag = "square" if i == 1 else ""
            res.append(f'\tPin[0.0000 {py:.2f}mil 80.00mil 15.00mil 86.00mil 35.00mil "{i}" "{i}" "{flag}"]')
        for i in range(half + 1, num_pins + 1):
            idx = i - half
            py = (half - idx) * pitch_mil
            res.append(f'\tPin[{width_mil:.2f}mil {py:.2f}mil 80.00mil 15.00mil 86.00mil 35.00mil "{i}" "{i}" ""]')
        res.append(f'\tElementLine [-50.00mil -50.00mil {width_mil+50.0:.2f}mil -50.00mil 10.00mil]')
        res.append(f'\tElementLine [{width_mil+50.0:.2f}mil -50.00mil {width_mil+50.0:.2f}mil {(half-1)*pitch_mil+50.0:.2f}mil 10.00mil]')
        res.append(f'\tElementLine [{width_mil+50.0:.2f}mil {(half-1)*pitch_mil+50.0:.2f}mil -50.00mil {(half-1)*pitch_mil+50.0:.2f}mil 10.00mil]')
        res.append(f'\tElementLine [-50.00mil {(half-1)*pitch_mil+50.0:.2f}mil -50.00mil -50.00mil 10.00mil]')
        res.append(f'\tElementArc [{width_mil/2.0:.2f}mil -50.00mil 40.00mil 40.00mil 0 180 10.00mil]')
        res.append(")")
        return "\n".join(res)

    def sip_elem(ref, val, x, y, num_pins, pitch_mil=100.0, horizontal=False):
        res = [f'Element["" "SIP{num_pins}" "{ref}" "{val}" {x:.2f}mil {y:.2f}mil 20.00mil -25.00mil 0 50 ""]', "("]
        for i in range(1, num_pins + 1):
            px = (i - 1) * pitch_mil if horizontal else 0.0
            py = 0.0 if horizontal else (i - 1) * pitch_mil
            flag = "square" if i == 1 else ""
            res.append(f'\tPin[{px:.2f}mil {py:.2f}mil 80.00mil 15.00mil 86.00mil 35.00mil "{i}" "{i}" "{flag}"]')
        res.append(")")
        return "\n".join(res)

    def dual_row_hdr(ref, val, x, y, num_pairs, pitch_mil=100.0, width_mil=100.0):
        total_pins = num_pairs * 2
        res = [f'Element["" "HDR2X{num_pairs}" "{ref}" "{val}" {x:.2f}mil {y:.2f}mil 25.00mil -35.00mil 0 50 ""]', "("]
        for i in range(1, num_pairs + 1):
            py = (i - 1) * pitch_mil
            p1 = (i - 1) * 2 + 1
            p2 = (i - 1) * 2 + 2
            flag = "square" if p1 == 1 else ""
            res.append(f'\tPin[0.0000 {py:.2f}mil 80.00mil 15.00mil 86.00mil 35.00mil "{p1}" "{p1}" "{flag}"]')
            res.append(f'\tPin[{width_mil:.2f}mil {py:.2f}mil 80.00mil 15.00mil 86.00mil 35.00mil "{p2}" "{p2}" ""]')
        res.append(f'\tElementLine [-40.00mil -40.00mil {width_mil+40.0:.2f}mil -40.00mil 10.00mil]')
        res.append(f'\tElementLine [{width_mil+40.0:.2f}mil -40.00mil {width_mil+40.0:.2f}mil {(num_pairs-1)*pitch_mil+40.0:.2f}mil 10.00mil]')
        res.append(f'\tElementLine [{width_mil+40.0:.2f}mil {(num_pairs-1)*pitch_mil+40.0:.2f}mil -40.00mil {(num_pairs-1)*pitch_mil+40.0:.2f}mil 10.00mil]')
        res.append(f'\tElementLine [-40.00mil {(num_pairs-1)*pitch_mil+40.0:.2f}mil -40.00mil -40.00mil 10.00mil]')
        res.append(")")
        return "\n".join(res)

    def cap_2p(ref, val, x, y, dx=200.0, dy=0.0):
        res = [f'Element["" "C200" "{ref}" "{val}" {x:.2f}mil {y:.2f}mil 15.00mil -20.00mil 0 45 ""]', "("]
        res.append(f'\tPin[0.0000 0.0000 80.00mil 15.00mil 86.00mil 35.00mil "1" "1" "square"]')
        res.append(f'\tPin[{dx:.2f}mil {dy:.2f}mil 80.00mil 15.00mil 86.00mil 35.00mil "2" "2" ""]')
        res.append(f'\tElementLine [-20.00mil -30.00mil {dx+20.0:.2f}mil -30.00mil 8.00mil]')
        res.append(f'\tElementLine [{dx+20.0:.2f}mil -30.00mil {dx+20.0:.2f}mil 30.00mil 8.00mil]')
        res.append(f'\tElementLine [{dx+20.0:.2f}mil 30.00mil -20.00mil 30.00mil 8.00mil]')
        res.append(f'\tElementLine [-20.00mil 30.00mil -20.00mil -30.00mil 8.00mil]')
        res.append(")")
        return "\n".join(res)

    # 1. Board Outline
    outline_lines.append(f'\tLine[0.0000 0.0000 {w:.2f}mil 0.0000 10.00mil 10.00mil ""]')
    outline_lines.append(f'\tLine[{w:.2f}mil 0.0000 {w:.2f}mil 4100.00mil 10.00mil 10.00mil ""]')
    outline_lines.append(f'\tLine[{w:.2f}mil 4100.00mil {w-100.0:.2f}mil 4200.00mil 10.00mil 10.00mil ""]')

    if is_compact:
        outline_lines.append(f'\tLine[{w-100.0:.2f}mil 4200.00mil 3750.00mil 4200.00mil 10.00mil 10.00mil ""]')
    else:
        outline_lines.append(f'\tLine[{w-100.0:.2f}mil 4200.00mil 5950.00mil 4200.00mil 10.00mil 10.00mil ""]')
        outline_lines.append('\tLine[5950.00mil 4200.00mil 5950.00mil 4480.00mil 10.00mil 10.00mil ""]')
        outline_lines.append('\tLine[5950.00mil 4480.00mil 5910.00mil 4520.00mil 10.00mil 10.00mil ""]')
        outline_lines.append('\tLine[5910.00mil 4520.00mil 4240.00mil 4520.00mil 10.00mil 10.00mil ""]')
        outline_lines.append('\tLine[4240.00mil 4520.00mil 4200.00mil 4480.00mil 10.00mil 10.00mil ""]')
        outline_lines.append('\tLine[4200.00mil 4480.00mil 4200.00mil 4200.00mil 10.00mil 10.00mil ""]')
        outline_lines.append('\tLine[4200.00mil 4200.00mil 3750.00mil 4200.00mil 10.00mil 10.00mil ""]')

    outline_lines.append('\tLine[3750.00mil 4200.00mil 3750.00mil 4480.00mil 10.00mil 10.00mil ""]')
    outline_lines.append('\tLine[3750.00mil 4480.00mil 3710.00mil 4520.00mil 10.00mil 10.00mil ""]')
    outline_lines.append('\tLine[3710.00mil 4520.00mil 740.00mil 4520.00mil 10.00mil 10.00mil ""]')
    outline_lines.append('\tLine[740.00mil 4520.00mil 700.00mil 4480.00mil 10.00mil 10.00mil ""]')
    outline_lines.append('\tLine[700.00mil 4480.00mil 700.00mil 4200.00mil 10.00mil 10.00mil ""]')
    outline_lines.append('\tLine[700.00mil 4200.00mil 400.00mil 4200.00mil 10.00mil 10.00mil ""]')
    outline_lines.append('\tLine[400.00mil 4200.00mil 400.00mil 4400.00mil 10.00mil 10.00mil ""]')
    outline_lines.append('\tLine[400.00mil 4400.00mil 0.0000 4400.00mil 10.00mil 10.00mil ""]')
    outline_lines.append('\tLine[0.0000 4400.00mil 0.0000 0.0000 10.00mil 10.00mil ""]')

    # PC Bracket Mounting Holes (3.2 mm / M3 plated)
    elements.append(
        'Element["" "M3_MOUNTING_HOLE" "H1" "3.2mm" 200.00mil 4300.00mil 0 0 0 60 ""] (\n'
        '\tPin[0.0000 0.0000 180.00mil 20.00mil 190.00mil 126.00mil "1" "1" ""]\n'
        ')'
    )
    elements.append(
        'Element["" "M3_MOUNTING_HOLE" "H2" "3.2mm" 200.00mil 200.00mil 0 0 0 60 ""] (\n'
        '\tPin[0.0000 0.0000 180.00mil 20.00mil 190.00mil 126.00mil "1" "1" ""]\n'
        ')'
    )

    # 2. Gold Edge Card Fingers
    for i in range(31):
        fx = 720.0 + i * 100.0
        bottom_lines.append(f'\tLine[{fx:.2f}mil 4220.00mil {fx:.2f}mil 4500.00mil 60.00mil 20.00mil ""]')
        top_lines.append(f'\tLine[{fx:.2f}mil 4220.00mil {fx:.2f}mil 4500.00mil 60.00mil 20.00mil ""]')

    if not is_compact:
        for i in range(18):
            fx = 4220.0 + i * 100.0
            bottom_lines.append(f'\tLine[{fx:.2f}mil 4220.00mil {fx:.2f}mil 4500.00mil 60.00mil 20.00mil ""]')
            top_lines.append(f'\tLine[{fx:.2f}mil 4220.00mil {fx:.2f}mil 4500.00mil 60.00mil 20.00mil ""]')

    # Signal Breakout Rows
    elements.append(sip_elem("BRK_B", "SIDE_B_SIGNALS", 720.0, 4050.0, 31, 100.0, horizontal=True))
    elements.append(sip_elem("BRK_A", "SIDE_A_SIGNALS", 720.0, 3900.0, 31, 100.0, horizontal=True))
    for i in range(31):
        fx = 720.0 + i * 100.0
        bottom_lines.append(f'\tLine[{fx:.2f}mil 4050.00mil {fx:.2f}mil 4220.00mil 30.00mil 15.00mil ""]')
        top_lines.append(f'\tLine[{fx:.2f}mil 3900.00mil {fx:.2f}mil 4220.00mil 30.00mil 15.00mil ""]')

    if not is_compact:
        elements.append(sip_elem("BRK_D", "SIDE_D_SIGNALS", 4220.0, 4050.0, 18, 100.0, horizontal=True))
        elements.append(sip_elem("BRK_C", "SIDE_C_SIGNALS", 4220.0, 3900.0, 18, 100.0, horizontal=True))
        for i in range(18):
            fx = 4220.0 + i * 100.0
            bottom_lines.append(f'\tLine[{fx:.2f}mil 4050.00mil {fx:.2f}mil 4220.00mil 30.00mil 15.00mil ""]')
            top_lines.append(f'\tLine[{fx:.2f}mil 3900.00mil {fx:.2f}mil 4220.00mil 30.00mil 15.00mil ""]')

    silk_texts.append('\tText[720.00mil 4150.00mil 0 45 "B1:GND B3:+5V B7:-12V B9:+12V B13:/IOW B14:/IOR B20:CLK B25:IRQ3 B29:+5V B31:GND" ""]')
    silk_texts.append('\tText[720.00mil 3820.00mil 0 45 "A1:/IOCHK A2..A9:D7..D0 A11:AEN A12..A31:A19..A0 (ADDRESS BUS)" ""]')
    if not is_compact:
        silk_texts.append('\tText[4220.00mil 4150.00mil 0 45 "D1:/MEMCS16 D2:/IOCS16 D3..D7:IRQ10..14 D16:+5V D18:GND" ""]')
        silk_texts.append('\tText[4220.00mil 3820.00mil 0 45 "C1:/SBHE C2..C8:LA23..17 C9:/MEMR C10:/MEMW C11..C18:D8..D15" ""]')

    # 3. Zone 1: Self-Contained Multi-Rail Power Bay
    elements.append(sip_elem("J_MOLEX", "ATX_MOLEX_4P", 350.0, 450.0, 4, 200.0, horizontal=False))
    silk_texts.append('\tText[180.00mil 400.00mil 0 50 "ATX MOLEX 4P (+12V, GND, GND, +5V)" ""]')
    elements.append(sip_elem("U_REG1", "LM1117_3V3", 350.0, 1150.0, 3, 100.0, horizontal=False))
    silk_texts.append('\tText[180.00mil 1100.00mil 0 45 "LM1117-3.3" ""]')
    elements.append(sip_elem("U_REG2", "LM1117_2V5", 350.0, 1500.0, 3, 100.0, horizontal=False))
    silk_texts.append('\tText[180.00mil 1450.00mil 0 45 "LM1117-2.5" ""]')
    elements.append(sip_elem("JP_PWR", "ISA_VS_MOLEX", 350.0, 1850.0, 3, 100.0, horizontal=False))
    silk_texts.append('\tText[180.00mil 1800.00mil 0 45 "PWR_SEL" ""]')

    # 4. Zone 4: Front-to-Back 8-Bit Bus Highway (BD0..BD7)
    hw_start_x = 750.0
    hw_end_x = w - 250.0
    for b in range(8):
        by = 200.0 + b * 30.0
        top_lines.append(f'\tLine[{hw_start_x:.2f}mil {by:.2f}mil {hw_end_x:.2f}mil {by:.2f}mil 20.00mil 10.00mil ""]')
        silk_texts.append(f'\tText[{hw_start_x - 120.0:.2f}mil {by - 10.0:.2f}mil 0 35 "BD{b}" ""]')
        silk_texts.append(f'\tText[{hw_end_x + 30.0:.2f}mil {by - 10.0:.2f}mil 0 35 "BD{b}" ""]')
    silk_texts.append(f'\tText[1500.00mil 160.00mil 0 60 "ZONE 4: FRONT-TO-BACK 8-BIT BUS HIGHWAY (BD0..BD7)" ""]')

    # 5. Zone 2: PC-Side I/O Decoding Bay
    elements.append(dip_ic("U1", "74LS688", 1000.0, 2700.0, 20, 300.0, 100.0))
    elements.append(dip_ic("SW1", "DIP_SW8", 1700.0, 2700.0, 16, 300.0, 100.0))
    elements.append(sip_elem("RN1", "10K_SIP9", 2300.0, 2700.0, 9, 100.0))
    elements.append(dip_ic("U2", "74LS138", 2700.0, 2700.0, 16, 300.0, 100.0))
    elements.append(sip_elem("JP_CS", "CS0..CS7", 3300.0, 2700.0, 8, 100.0))
    elements.append(sip_elem("JP_WAIT", "RDY_NOWS_BALE_CHK", 3550.0, 2700.0, 4, 100.0))
    silk_texts.append('\tText[3480.00mil 2620.00mil 0 45 "WAIT/TIMING" ""]')

    elements.append(dip_ic("U3", "74LS245_LOW", 1000.0, 3200.0, 20, 300.0, 100.0))
    if not is_compact:
        elements.append(dip_ic("U4", "74LS245_HIGH", 1800.0, 3200.0, 20, 300.0, 100.0))
        elements.append(dip_ic("U5", "GAL16V8/PAL", 2600.0, 3200.0, 20, 300.0, 100.0))
        elements.append(sip_elem("JP_IRQ", "IRQ_SELECT", 3300.0, 3200.0, 8, 100.0))
        elements.append(sip_elem("J_16BIT", "/IOCS16_/MEMCS16", 3550.0, 3200.0, 3, 100.0))
        silk_texts.append('\tText[3480.00mil 3120.00mil 0 45 "16BIT J1" ""]')
        elements.append(dip_ic("U6_MCU", "ATmega328P-PU", 3800.0, 2700.0, 28, 300.0, 100.0))
        silk_texts.append('\tText[3780.00mil 2600.00mil 0 60 "AVR MCU (ATmega328P) / ISACard SITE" ""]')

    # Zone 3: J_INT_BUS Dual-Row Boundary Header (34-pin, 2x17)
    elements.append(dual_row_hdr("J_INT_BUS", "JDR_INTERNAL_BUS", 4150.0, 2700.0, 17, 100.0, 100.0))
    silk_texts.append('\tText[4100.00mil 2620.00mil 0 50 "J_INT_BUS (34P)" ""]')

    # Decoupling caps for logic bay
    elements.append(cap_2p("C1", "0.1uF", 1000.0, 2550.0))
    elements.append(cap_2p("C2", "0.1uF", 2700.0, 2550.0))
    elements.append(cap_2p("C3", "0.1uF", 1000.0, 3650.0))
    if not is_compact:
        elements.append(cap_2p("C4", "0.1uF", 1800.0, 3650.0))
        elements.append(cap_2p("C5", "0.1uF", 2600.0, 3650.0))
        elements.append(cap_2p("C6", "0.1uF", 3800.0, 2550.0))

    silk_texts.append('\tText[950.00mil 2500.00mil 0 65 "I/O BASE ADDRESS COMPARATOR (74LS688) & DIP-8" ""]')
    silk_texts.append('\tText[2650.00mil 2500.00mil 0 65 "SUB-DECODER (74LS138)" ""]')
    silk_texts.append('\tText[3250.00mil 2620.00mil 0 50 "/CS0../CS7" ""]')
    silk_texts.append('\tText[950.00mil 3100.00mil 0 65 "DATA TRANSCEIVER (D0..D7)" ""]')
    if not is_compact:
        silk_texts.append('\tText[1750.00mil 3100.00mil 0 65 "DATA TRANSCEIVER (D8..D15)" ""]')
        silk_texts.append('\tText[2550.00mil 3100.00mil 0 65 "OPTIONAL GAL16V8 PLD" ""]')
        silk_texts.append('\tText[3250.00mil 3120.00mil 0 50 "IRQ ROUTING" ""]')

    # 6. Zone 5: Bank 1 — Universal Combo DIL-600 / DIL-300 Overlapped Prototyping Bank
    # Row 1 (Outer Top): Y = 1000 mil. 5 tie pads extend UP (Y = 500..900)
    # Row 2 (Intermediate Overlapped DIL-300): Y = 1300 mil (300 mil pitch from Row 1)
    # Row 3 (Outer Bottom DIL-600): Y = 1600 mil (600 mil pitch from Row 1). 5 tie pads extend DOWN (Y = 1700..2100)
    # Row 2 is bridged to Row 3 via bottom copper traces!
    # Intra-footprint power: +V_BANK1 at Y = 1100 mil, GND at Y = 1200 mil on Top Layer.
    start_x = 750.0
    num_cols_upper = int((w - start_x - 150.0) / 100.0)
    end_x_upper = start_x + (num_cols_upper - 1) * 100.0

    # Bank 1 Power Selector Header (4-Pin SIP: +5V, +3.3V, +2.5V, +V_BANK1)
    elements.append(sip_elem("JP_VCC_BANK1", "VCC_SEL_BANK1", start_x - 150.0, 1100.0, 4, 100.0, horizontal=False))
    silk_texts.append(f'\tText[{start_x - 220.0:.2f}mil 1050.00mil 0 45 "V_B1" ""]')

    for c in range(num_cols_upper):
        col_x = start_x + c * 100.0
        ref = f"B1_C{c+1:03d}"
        # 17 pins total: Y = 500..2100 mil
        elements.append(sip_elem(ref, "", col_x, 500.0, 17, 100.0, horizontal=False))

        # Bottom layer: Top tie strip (Y = 500..1000)
        bottom_lines.append(f'\tLine[{col_x:.2f}mil 500.00mil {col_x:.2f}mil 1000.00mil 30.00mil 15.00mil ""]')
        # Bottom layer: Intermediate DIL-300 row (Y = 1300) bridged to Outer DIL-600 row (Y = 1600)
        bottom_lines.append(f'\tLine[{col_x:.2f}mil 1300.00mil {col_x:.2f}mil 1600.00mil 30.00mil 15.00mil ""]')
        # Bottom layer: Bottom tie strip (Y = 1600..2100)
        bottom_lines.append(f'\tLine[{col_x:.2f}mil 1600.00mil {col_x:.2f}mil 2100.00mil 30.00mil 15.00mil ""]')

    # Top layer: Heavy horizontal intra-footprint power rails
    top_lines.append(f'\tLine[{start_x:.2f}mil 1100.00mil {end_x_upper:.2f}mil 1100.00mil 40.00mil 20.00mil ""]')
    top_lines.append(f'\tLine[{start_x:.2f}mil 1200.00mil {end_x_upper:.2f}mil 1200.00mil 40.00mil 20.00mil ""]')
    # Barrier rails
    top_lines.append(f'\tLine[{start_x:.2f}mil 450.00mil {end_x_upper:.2f}mil 450.00mil 40.00mil 20.00mil ""]')
    top_lines.append(f'\tLine[{start_x:.2f}mil 2150.00mil {end_x_upper:.2f}mil 2150.00mil 40.00mil 20.00mil ""]')

    silk_texts.append(f'\tText[{start_x - 120.0:.2f}mil 1080.00mil 0 50 "+V_B1" ""]')
    silk_texts.append(f'\tText[{end_x_upper + 30.0:.2f}mil 1080.00mil 0 50 "+V_B1" ""]')
    silk_texts.append(f'\tText[{start_x - 120.0:.2f}mil 1180.00mil 0 50 "GND" ""]')
    silk_texts.append(f'\tText[{end_x_upper + 30.0:.2f}mil 1180.00mil 0 50 "GND" ""]')

    # Silkscreen outlines for Bank 1 (DIL-600 outer, DIL-300 nested)
    silk_lines.append(f'\tLine[{start_x - 50.0:.2f}mil 950.00mil {end_x_upper + 50.0:.2f}mil 950.00mil 12.00mil 10.00mil ""]')
    silk_lines.append(f'\tLine[{start_x - 50.0:.2f}mil 1650.00mil {end_x_upper + 50.0:.2f}mil 1650.00mil 12.00mil 10.00mil ""]')
    silk_lines.append(f'\tLine[{start_x - 50.0:.2f}mil 1350.00mil {end_x_upper + 50.0:.2f}mil 1350.00mil 8.00mil 10.00mil ""]')

    silk_texts.append(f'\tText[1500.00mil 470.00mil 0 55 "TOP TIE STRIP (5 PADS/PIN PERPENDICULAR)" ""]')
    silk_texts.append(f'\tText[1500.00mil 970.00mil 0 65 "BANK 1 ROW 1: DIL-600 / DIL-300 TOP PIN ROW" ""]')
    silk_texts.append(f'\tText[1500.00mil 1270.00mil 0 65 "BANK 1 ROW 2: OVERLAPPED DIL-300 (0.30 INCH) INTERMEDIATE ROW" ""]')
    silk_texts.append(f'\tText[1500.00mil 1670.00mil 0 65 "BANK 1 ROW 3: DIL-600 (0.60 INCH) BOTTOM PIN ROW" ""]')
    silk_texts.append(f'\tText[1500.00mil 2050.00mil 0 55 "BOTTOM TIE STRIP (5 PADS/PIN PERPENDICULAR)" ""]')

    # 7. Zone 5: Bank 2 — DIL-300 Prototyping Bank (in non-compact variants)
    if not is_compact:
        start_xl = 4400.0
        num_cols_lower = int((w - start_xl - 150.0) / 100.0)
        end_xl = start_xl + (num_cols_lower - 1) * 100.0

        # Bank 2 Power Selector Header (4-Pin SIP)
        elements.append(sip_elem("JP_VCC_BANK2", "VCC_SEL_BANK2", start_xl - 150.0, 2800.0, 4, 100.0, horizontal=False))
        silk_texts.append(f'\tText[{start_xl - 220.0:.2f}mil 2750.00mil 0 45 "V_B2" ""]')

        for c in range(num_cols_lower):
            col_x = start_xl + c * 100.0
            ref = f"B2_C{c+1:03d}"
            # 14 pins total: Y = 2300..3600 mil
            elements.append(sip_elem(ref, "", col_x, 2300.0, 14, 100.0, horizontal=False))

            # Bottom layer: Top tie strip + Row 1 (Y = 2300..2800)
            bottom_lines.append(f'\tLine[{col_x:.2f}mil 2300.00mil {col_x:.2f}mil 2800.00mil 30.00mil 15.00mil ""]')
            # Bottom layer: Bottom tie strip + Row 2 (Y = 3100..3600)
            bottom_lines.append(f'\tLine[{col_x:.2f}mil 3100.00mil {col_x:.2f}mil 3600.00mil 30.00mil 15.00mil ""]')

        # Top layer: Heavy horizontal intra-footprint power rails
        top_lines.append(f'\tLine[{start_xl:.2f}mil 2900.00mil {end_xl:.2f}mil 2900.00mil 40.00mil 20.00mil ""]')
        top_lines.append(f'\tLine[{start_xl:.2f}mil 3000.00mil {end_xl:.2f}mil 3000.00mil 40.00mil 20.00mil ""]')
        top_lines.append(f'\tLine[{start_xl:.2f}mil 3650.00mil {end_xl:.2f}mil 3650.00mil 40.00mil 20.00mil ""]')

        silk_texts.append(f'\tText[{start_xl - 120.0:.2f}mil 2880.00mil 0 50 "+V_B2" ""]')
        silk_texts.append(f'\tText[{end_xl + 30.0:.2f}mil 2880.00mil 0 50 "+V_B2" ""]')
        silk_texts.append(f'\tText[{start_xl - 120.0:.2f}mil 2980.00mil 0 50 "GND" ""]')
        silk_texts.append(f'\tText[{end_xl + 30.0:.2f}mil 2980.00mil 0 50 "GND" ""]')

        silk_texts.append(f'\tText[4500.00mil 2250.00mil 0 55 "BANK 2: DIL-300 (0.30 INCH) PROTOTYPING BANK [5 PADS/PIN]" ""]')
        silk_texts.append(f'\tText[4500.00mil 2770.00mil 0 65 "BANK 2 ROW 1: DIL-300 TOP PIN ROW" ""]')
        silk_texts.append(f'\tText[4500.00mil 3170.00mil 0 65 "BANK 2 ROW 2: DIL-300 BOTTOM PIN ROW" ""]')

    # Distributed bypass capacitors under the sockets / rails
    num_caps = int((w - 1500.0) / 1500.0) + 1
    for idx in range(num_caps):
        cx = 1500.0 + idx * 1500.0
        if cx < (w - 300.0):
            elements.append(cap_2p(f"CB1_{idx+1}", "0.1uF", cx, 1150.0, 0.0, 50.0))
            if not is_compact and cx >= 4400.0:
                elements.append(cap_2p(f"CB2_{idx+1}", "0.1uF", cx, 2950.0, 0.0, 50.0))

    # 8. Rear Bracket Area & Universal 37-Pin D-Sub Pattern
    elements.append(sip_elem("DSUB_ROW1", "DSUB_UPPER", 300.0, 800.0, 19, 109.0, horizontal=False))
    elements.append(sip_elem("DSUB_ROW2", "DSUB_LOWER", 420.0, 854.0, 18, 109.0, horizontal=False))
    elements.append(sip_elem("IDC_HDR1", "PIN1..17", 480.0, 1400.0, 17, 100.0, horizontal=False))
    elements.append(sip_elem("IDC_HDR2", "PIN18..34", 580.0, 1400.0, 17, 100.0, horizontal=False))
    silk_texts.append('\tText[200.00mil 700.00mil 0 50 "UNIVERSAL DB9..DB37 / IDC-34 BRACKET INTERFACE" ""]')

    # 9. Silkscreen Title & Lineage
    if is_full_length:
        model_name = "FULL-LENGTH 13.12 INCH (IBM PC/AT PROTOTYPE ADAPTER)"
    elif is_compact:
        model_name = "COMPACT 100MM BUDGET POOL (MONOTECH HERITAGE)"
    else:
        model_name = "3/4 AT LENGTH (8.50 INCH)"

    silk_texts.append(f'\tText[600.00mil 100.00mil 0 100 "STRIPBOARD REV 1.2 — 16-BIT ISA PROTOTYPING PLATFORM [{model_name}]" ""]')
    silk_texts.append('\tText[600.00mil 50.00mil 0 65 "JDR-PR10, IBM AT & profdc9 HERITAGE // OPEN HARDWARE LGPLv3" ""]')
    silk_texts.append(f'\tText[{w - 2300.0:.2f}mil 50.00mil 0 65 "LEPTON-EDA & PCB-RND SYNTHESIZER" ""]')

    content = f"""PCB["Stripboard Rev 1.2 (16-Bit ISA Prototyping)" {w:.2f}mil {h:.2f}mil]
Grid[100.00mil 0.0000 0.0000 0]
PolyArea[200000000.000000]
Thermal[0.500000]
DRC[10.00mil 10.00mil 3.00mil 10.00mil 15.00mil 10.00mil]
Flags("nameonpcb,uniquename,clearnew,snappin")
Groups("1,c:2:3:4:5:6,s:7:8")
Styles["Signal,10.00mil,30.00mil,16.00mil,10.00mil:Power,20.00mil,45.00mil,25.00mil,10.00mil:Fat,30.00mil,50.00mil,25.00mil,10.00mil:Skinny,3.00mil,20.00mil,10.00mil,3.00mil"]
{chr(10).join(elements)}
Layer(1 "top")
(
{chr(10).join(top_lines)}
)
Layer(2 "ground") ()
Layer(3 "signal2") ()
Layer(4 "signal3") ()
Layer(5 "power") ()
Layer(6 "bottom")
(
{chr(10).join(bottom_lines)}
)
Layer(7 "outline")
(
{chr(10).join(outline_lines)}
)
Layer(8 "silk")
(
{chr(10).join(silk_lines)}
{chr(10).join(silk_texts)}
)
"""
    with open(pcb_path, "w") as f:
        f.write(content)
    print(f"Generated {pcb_path}")

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    out_std = os.path.join(base_dir, "stripboard_rev1.2_isa.pcb")
    out_full = os.path.join(base_dir, "stripboard_rev1.2_isa_fulllength.pcb")
    out_compact = os.path.join(base_dir, "stripboard_rev1.2_isa_compact100.pcb")

    generate_board(out_std, 8500.0, is_full_length=False, is_compact=False)
    generate_board(out_full, 13120.0, is_full_length=True, is_compact=False)
    generate_board(out_compact, 4000.0, is_full_length=False, is_compact=True)

    print("Rendering photorealistic previews using pcb-rnd...")
    cmd_render_std = [
        "pcb-rnd", "-x", "png",
        "--dpi", "300",
        "--photo-mode",
        "--outfile", os.path.join(base_dir, "stripboard_rev1.2_isa_preview_300dpi.png"),
        out_std
    ]
    subprocess.run(cmd_render_std, check=True)

    cmd_render_std_bottom = [
        "pcb-rnd", "-x", "png",
        "--dpi", "300",
        "--photo-mode",
        "--photo-flip-x",
        "--outfile", os.path.join(base_dir, "stripboard_rev1.2_isa_bottom_preview_300dpi.png"),
        out_std
    ]
    subprocess.run(cmd_render_std_bottom, check=True)

    cmd_render_full = [
        "pcb-rnd", "-x", "png",
        "--dpi", "150",
        "--photo-mode",
        "--outfile", os.path.join(base_dir, "stripboard_rev1.2_isa_fulllength_preview.png"),
        out_full
    ]
    subprocess.run(cmd_render_full, check=True)

    cmd_render_compact = [
        "pcb-rnd", "-x", "png",
        "--dpi", "300",
        "--photo-mode",
        "--outfile", os.path.join(base_dir, "stripboard_rev1.2_isa_compact100_preview.png"),
        out_compact
    ]
    subprocess.run(cmd_render_compact, check=True)

    print("All 3 variants and previews generated successfully!")

if __name__ == "__main__":
    main()
