"""Selected parts for the arm board, by reference. Source of truth for the MPN, Manufacturer,
LCSC and Sourcing fields in the KiCad schematic and for the M1 bill of materials.

price = USD each at quantity 1, seen 2026-12-22 on LCSC through the KiCad MCP parts search, unless
the note says otherwise. None = no price checked. Prices and stock change; recheck before ordering.
"""
from collections import namedtuple

Part = namedtuple('Part', 'mpn mfr lcsc price note value footprint', defaults=(None, None))
Y, TI, SEM = 'Yageo', 'Texas Instruments', 'Samsung Electro-Mechanics'
CODE = 'ordering code follows the Yageo series code; stock not checked'


def r(refs, code, size='0603', tol='F', lcsc='', note=CODE):
    return {x: Part(f'RC{size}{tol}R-07{code}L', Y, lcsc, None, note) for x in refs.split()}


def p(refs, *a, **k):
    return {x: Part(*a, **k) for x in refs.split()}


PARTS = {}
for d in (
    r('R1 R2 R4', '1K', '0402'), r('R3', '10K', '0402'),
    r('R5 R6 R9 R20 R23 R24 R27 R38 R60 R61 R64', '10K'),
    r('R7 R10 R25 R28 R45 R54 R63 R67 R71 R72', '100K', lcsc='C14675'),
    r('R14 R32 R41 R46 R50 R56 R65', '100K', lcsc='C14675'),
    r('R8 R16 R17 R18 R19 R21 R26 R34 R35 R36 R37 R39 R57', '0R', tol='J'),
    r('R11 R29', '2K'), r('R12 R30 R68 R69', '1K'), r('R13 R22 R31 R40', '100R'),
    r('R15 R33', '47K'), r('R43', '10R'), r('R44', '24K9'), r('R47', '15K'), r('R49', '22K'),
    p('R51', 'RC0603FR-0721K5L', Y, 'C112318', 0.0009, 'stock not shown', '21.5k 1% (clamp on ~14.4 V, off ~13.9 V)'),
    r('R52', '1M'), r('R58', '17K4'),
    r('R59', '33K2', lcsc='C185338'), r('R62', '220R'), r('R66', '33K'), r('R48', '2K2', '1206'),
    p('R53', 'RT0603DRE07100KL', Y, 'C327122', 0.0157, '0.5 %, thin film'),
    p('R55', 'RT0603DRE0716K9L', Y, '', None, '0.5 %; ' + CODE),
    p('R70', 'AC0805FR-7W120RL', Y, 'C727984', 0.0116, '0.25 W'),
    p('R42', 'CW0052R200JE12', 'Vishay Dale', '', None,
      'wirewound 5 W; 10x rated power for 5 s (Vishay 30215). Value and packaging code to confirm at the distributor',
      '2.2R 5W wirewound brake load', 'Resistor_THT:R_Axial_Power_L25.0mm_W9.0mm_P27.94mm'),
    p('C1 C2 C3 C4 C5 C6 C9 C10 C11', 'CL05B104KO5NNNC', SEM, 'C1525', 0.006, 'stock not shown'),
    p('C7 C8', 'CL05A105KQ5NNNC', SEM, 'C107372', 0.0042, ''),
    p('C12 C13', 'CL05C150JB5NNNC', SEM, 'C86285', 0.0059, 'stock not shown'),
    p('C15 C18 C20 C22 C25 C27 C40', 'CL10B102KB8NNNC', SEM, 'C1588', 0.0059, 'stock not shown'),
    p('C17 C24 C36 C42 C50 C53 C54 C56', 'CC0603KRX7R9BB104', Y, 'C14663', 0.0106, '50 V; stock not shown'),
    p('C16 C23 C34 C37 C51 C52', 'CC1210KKX7R8BB106', Y, 'C700527', 0.2294, ''),
    p('C19 C26 C30 C31 C41', 'CC0603KRX5R6BB105', Y, 'C106214', 0.0105, '10 V X5R'),
    p('C32 C45 C49', 'C0603C105K4PACTU', 'KEMET', 'C2181804', 0.0477, '16 V X5R'),
    p('C28 C29', 'TCC1206X5R226K250HT', 'CCTC', 'C5448922', 0.1709, '', '22uF 25V X5R'),
    p('C38', 'GCM21BR71E225KA73L', 'Murata', 'C126591', 0.0827, ''),
    p('C39 C44', 'HGC0603R7103K500NTHJ', 'Chinocera', 'C482472', 0.0035, ''),
    p('C46 C47 C48', 'CC1210KKX7R8BB226', Y, 'C5341638', 0.735,
      'replaces 47 uF 16 V X7R, which has no practical source', '22uF 25V X7R'),
    p('C33 C35', 'APSG250ELL471MJB5S', 'Chemi-Con', '', None,
      '14 mohm, 5 A rms at 100 kHz per DigiKey listing; price not seen', '470uF 25V polymer (bulk)'),
    p('C55', '25ZLH470MEFC10X12.5', 'Rubycon', '', None, 'DigiKey listing; price not seen'),
    p('D1', '19-217/G7C-AN1P2/6T', 'Everlight', 'C2986030', 0.0157, 'VF 2 V'),
    p('D2 D3', 'BAT54S,215', 'Nexperia', 'C47546', None, ''),
    p('D5', 'SMAJ15CA', 'Littelfuse', '', None, 'no match in the LCSC search; use a stocking distributor'),
    p('D6', 'SMCJ15A-13-F', 'Diodes Inc.', 'C135138', 0.3643, 'stock 248'),
    p('D7', 'SS24', 'various', 'C7420362', None, '40 V 2 A'),
    p('D8', 'BZT52C5V1-7-F', 'Diodes Inc.', 'C151588', 0.0748, '', '5.1V zener 370mW (clamp VDD)'),
    p('J1', 'SM03B-SRSS-TB(LF)(SN)', 'JST', 'C160403', 0.1864, ''),
    p('J2 J4', 'B4B-XH-A(LF)(SN)', 'JST', 'C144395', 0.0568, '3 A per contact'),
    p('J3 J5', '1715721', 'Phoenix Contact', '', None, 'MKDS 1,5/2-5,08; 17.5 A nominal (2016 sheet), 10 A CSA',
      'Motor out (17.5 A IEC / 10 A CSA)'),
    p('J6', 'XT90PW-M.G.Y', 'Changzhou Amass', 'C3040689', 0.8557, 'listed 30 A at LCSC'),
    p('J7', 'TSW-103-07-G-S', 'Samtec', '', None, 'contact rating against 2.3 A stall still to be cited', 'Servo (S, +, -)'),
    p('J8', 'SM10B-GHS-TB', 'JST', 'C2683602', 0.3911, '1 A per contact'),
    p('L2', 'VLS6045EX-220M-H', 'TDK', 'C501934', 0.2838, '1.9 A / 2.4 A', '22uH',
      'Inductor_SMD:L_TDK_VLS6045EX_VLS6045AF'),
    p('L3', 'SRP1265A-6R8M', 'Bourns', '', 0.642, 'price from an Octopart listing, quantity break not stated; Isat 18 A, Irms 11.5 A',
      '6.8uH 18A sat', 'Inductor_SMD:L_Bourns_SRP1245A'),
    p('Q1', 'CSD18563Q5A', TI, '', 3.36, 'price from DigiKey; 60 V, 10.8 mohm max at 4.5 V', 'CSD18563Q5A',
      'Package_SON:VSONP-8-1EP_5x6_P1.27mm'),
    p('Q2 Q3', 'L2N7002LT1G', 'LRC', 'C12779', 0.0154, ''),
    p('SW1 SW2', 'PTS810SJG250SMTRLFS', 'C&K', 'C221895', 0.3422, ''),
    p('U1', 'RP2040', 'Raspberry Pi', 'C2040', 1.00, ''),
    p('U2', 'W25Q16JVSSIQ', 'Winbond', 'C131025', 1.26, ''),
    p('U3 U17', 'SN74LVC1G08DBVR', TI, 'C7666', 0.0451, ''),
    p('U4 U16', 'DRV8245HQRXZRQ1', TI, '', 5.957, 'not at LCSC; price from the December 2026 shortlist'),
    p('U5 U6 U13 U15', 'TPD4E05U06DQAR', TI, '', None, 'TI part; a pin-compatible C19829470 is listed at LCSC'),
    p('U7', 'LM4040AIM3X-2.5/NOPB', TI, 'C111866', 0.89, '0.1 %'),
    p('U8', 'LMR36510ADDAR', TI, 'C1858393', 1.76, ''),
    p('U9', 'TLV75533PDBVR', TI, 'C404027', 0.12, ''),
    p('U10', 'TLV7031DBVR', TI, 'C2869832', 0.386, ''),
    p('U11', 'LM61460AFSQRJRRQ1', TI, 'C2876600', 1.83, 'forced-PWM version, same pinout; was LM61460AASQRJRRQ1 at $11.39',
      'LM61460AFSQRJRRQ1'),
    p('U12', 'SN74AHCT1G125DBVR', TI, 'C7484', 0.10, ''),
    p('U14', 'THVD1451DR', TI, 'C2671319', 3.50, ''),
    p('Y1', 'ABM8-272-T3', 'Abracon', '', None, 'crystal used in the RP2040 design guide'),
):
    PARTS.update(d)
