"""Milestone 1 power, current, heat, tolerance and energy budgets for the arm board and hub entry.
Paper calculations only: nothing here is measured. Run from the repo root; writes CSV files to the M1 bundle.
Every row names its basis: DS = manufacturer data, INPUT = accepted by Andrew, EST = estimate, CALC = arithmetic.
"""
import csv
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from arm_board_parts import PARTS  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / 'reviews/M1_architecture-and-parts/data'
VBAT = [12.6, 11.1, 9.6, 9.0]


def write(name, head, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / name).open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(head)
        w.writerows([[f'{x:.4g}' if isinstance(x, float) else x for x in r] for r in rows])
    print(name, len(rows), 'rows')


def corners(fn, *ranges):
    v = [fn(*c) for c in itertools.product(*ranges)]
    return min(v), max(v)


def tol(x, pct):
    return x * (1 - pct / 100), x * (1 + pct / 100)


# --- thresholds and tolerances -------------------------------------------------
def itrip(v, k, r):
    return v * k / r


it_typ = itrip(2.31, 6400, 2000)
it_v = [itrip(v, 6400, 2000) for v in (2.08, 2.54)]
it_all = corners(itrip, (2.08, 2.54), tol(6400, 5), tol(2000, 1))


def servo(vfb, rt, rb):
    return vfb * (1 + rt / rb)


sv = corners(servo, tol(1.0, 1), tol(100e3, .5), tol(16.9e3, .5))


def clamp(vref, r50, r51, r52, vout, vos):
    v = vref + vos
    return r50 * (v / r50 + v / r51 + (v - vout) / r52)


con = corners(clamp, tol(2.5, .1), tol(100e3, 1), tol(21.5e3, 1), tol(1e6, 1), (0,), (-.0165, .0165))
coff = corners(clamp, tol(2.5, .1), tol(100e3, 1), tol(21.5e3, 1), tol(1e6, 1), (4.8, 5.4), (-.0165, .0165))
clamp_on, clamp_off = clamp(2.5, 1e5, 21.5e3, 1e6, 0, 0), clamp(2.5, 1e5, 21.5e3, 1e6, 5.1, 0)


def uvlo(v, rt, rb):
    return v * (1 + rt / rb)


uvr = corners(uvlo, tol(1.263, 5), tol(100e3, 1), tol(17.4e3, 1))
uvf = (uvr[0] * .68, uvr[1] * .76)
write('thresholds.csv', ['quantity', 'unit', 'min', 'typ', 'max', 'requirement', 'margin_or_result', 'basis'], [
    ['Motor current regulation, reference spread only', 'A', it_v[0], it_typ, it_v[1], 'about 7.4 A (D-007)', 'meets target', 'DS DRV8245-Q1 p17 VITRIP level 4'],
    ['Motor current regulation, plus 5 % mirror gain and 1 % RIPROPI', 'A', it_all[0], it_typ, it_all[1],
     'below 32 A driver OCP and 10 A CSA terminal rating', f'{10 - it_all[1]:.2f} A to terminal rating', 'CALC worst corner'],
    ['Current-sense voltage at worst regulation current', 'V', '', it_typ / 6400 * 2000, 2.54, 'below 3.3 V ADC range', '0.76 V', 'CALC'],
    ['Servo rail', 'V', sv[0], servo(1, 1e5, 16.9e3), sv[1], '6.8 to 7.0 V nominal target; 7.4 V servo maximum',
     f'{7.4 - sv[1]:.2f} V to servo maximum; corners leave the 6.8 to 7.0 V band', 'DS LM61460-Q1 p7 FB 1 %; R 0.5 %'],
    ['Brake clamp turns on', 'V', con[0], clamp_on, con[1], 'above full pack (12.6 V; LiHV 13.05 V) and below 15 V TVS standoff',
     f'{con[0] - 12.6:.2f} V above 12.6 V, {con[0] - 13.05:.2f} V above LiHV, {15 - con[1]:.2f} V below standoff', 'DS TLV7031 offset 8 mV + half of 17 mV hysteresis; LM4040A 0.1 %; R 1 %'],
    ['Brake clamp turns off', 'V', coff[0], clamp_off, coff[1], 'above full pack, or the clamp drains the battery',
     f'{coff[0] - 12.6:.2f} V above 12.6 V, {coff[0] - 13.05:.2f} V above LiHV', 'CALC; output high 4.8 to 5.4 V'],
    ['Servo buck start (rising input)', 'V', uvr[0], uvlo(1.263, 1e5, 17.4e3), uvr[1], 'starts at 9.6 V motor-bus cutoff',
     f'{9.6 - uvr[1]:.2f} V', 'DS LM61460-Q1 p6 VEN 1.263 V 5 %'],
    ['Servo buck stop (falling input)', 'V', uvf[0], uvlo(1.263, 1e5, 17.4e3) * .72, uvf[1], 'below 9.6 V', f'{9.6 - uvf[1]:.2f} V', 'DS hysteresis 24/28/32 %'],
    ['VMOTOR sense at 24.4 V TVS clamp', 'V', '', 24.4 * 15 / 115, '', 'below 3.3 V', f'{3.3 - 24.4 * 15 / 115:.2f} V', 'CALC'],
])

# --- currents --------------------------------------------------------------------
P_SERVO = 2.3 * 6.92
rows = []
CASES = [('regulation limit, worst corner', it_all[1], 2.3), ('regulation limit, typical', it_typ, 2.3),
         ('proposed firmware average limit', 4.0, 2.3), ('walking illustration', 3.0, 0.7)]
for (case, im, isv), v in itertools.product(CASES, VBAT):
    servo_in = isv * 6.92 / .90 / v
    logic = 5 * .25 / .85 / v
    arm = 2 * im + servo_in
    pi = 5.1 * 5 / .90 / v
    rows.append([case, v, im, servo_in, logic, arm, 4 * (arm + logic) + pi, pi])
write('current_budget.csv', ['case', 'battery_V', 'per_motor_A', 'servo_input_A_per_arm', 'logic_input_A_per_arm',
                             'VMOTOR_A_per_arm', 'robot_total_A', 'of_which_Pi_A'], rows)
worst = max(r[6] for r in rows)
arm_w = max(r[5] for r in rows)

# --- rail loads ---------------------------------------------------------------------
write('logic_rail_budget.csv', ['load', 'rail', 'mA', 'basis'], [
    ['RP2040', '+3V3', 100, 'EST upper planning value; to confirm in the RP2040 datasheet power section'],
    ['W25Q16 flash', '+3V3', 25, 'EST read/program peak'],
    ['THVD1451 quiescent', '+3V3', 3, 'DS THVD1451, driver and receiver on, max'],
    ['THVD1451 driving 120 ohm', '+3V3', 28, 'CALC 3.3 V / 120 ohm upper bound'],
    ['Two encoders with pull-ups', '+3V3', 20, 'EST; encoder supply current not published'],
    ['Status LED and pull-ups', '+3V3', 5, 'CALC'],
    ['Total on +3V3', '+3V3', 181, 'limit 500 mA (DS TLV755P)'],
    ['Servo signal buffer and pull-ups', '+5V', 10, 'EST'],
    ['Total on +5V', '+5V', 191, 'limit 1000 mA (DS LMR36510)'],
    ['Input from VLOGIC at 9.0 V', 'VLOGIC', round(5 * 191 / .85 / 9), 'limit 500 mA hub polyfuse; 2 A across two GH contacts'],
])

# --- heat ------------------------------------------------------------------------------
rows = []
for i in (3.0, 4.0, 4.8, it_typ):
    cold, hot = i * i * (.0156 + .0152), i * i * (.0304 + .0304)
    sw = 12.6 * i * 20e3 * 12.6 / 26e6
    for amb in (25, 40, 60):
        rows.append(['DRV8245 (one of two)', i, amb, cold + sw, hot + sw, amb + 41.3 * (hot + sw), 150,
                     'continuous; 20 kHz, 26 V/us; RthJA 41.3 C/W on the TI board'])
ldo = .181 * (5 - 3.3)
rows += [['LM61460 at servo stall', 2.3, 60, '', P_SERVO * (1 / .90 - 1), 60 + 25 * P_SERVO * (1 / .90 - 1), 150, '90 % efficiency EST; 25 C/W on the TI EVM'],
         ['TLV75533 (SOT-23-5)', .181, 60, '', ldo, 'see note', 125, 'RthJA depends on the DBV thermal table; close in the thermal estimate'],
         ['L3 copper loss', 2.3, 60, '', 2.3 ** 2 * .0115, '', 150, 'DS Bourns DCR 11.5 mohm max'],
         ['Q1 while clamping', 14.4 / 2.2, 60, '', (14.4 / 2.2) ** 2 * .0108, '', 150, 'DS TI 10.8 mohm max at 4.5 V']]
write('heat_budget.csv', ['part', 'current_A', 'ambient_C', 'loss_W_25C_die', 'loss_W_hot_die', 'est_junction_C', 'limit_C', 'basis'], rows)

# --- braking energy ------------------------------------------------------------------------
R = 12 / 9.2
rows = []
for m, h in itertools.product((5, 10, 15), (.05, .1, .2, .3, .5)):
    e = m * 9.81 * h
    rows.append([m, h, e, e / 4, 250, 250 / (e / 4)])
write('braking_energy.csv', ['robot_mass_kg', 'drop_m', 'total_J', 'J_per_arm_if_shared', 'brake_resistor_J_per_5s_event', 'margin_ratio'], rows)
write('braking_power.csv', ['quantity', 'value', 'unit', 'basis'], [
    ['Motor winding resistance', R, 'ohm', 'CALC 12 V / 9.2 A, goBILDA sheet'],
    ['Most power one motor can return at 12 V back-EMF', 12 ** 2 / (4 * R), 'W', 'CALC matched-load bound E^2/4R'],
    ['Most power one arm can return', 12 ** 2 / (2 * R), 'W', 'CALC two motors'],
    ['Arm return current at 14.4 V', 12 ** 2 / (2 * R) / 14.4, 'A', 'CALC'],
    ['Brake resistor power at 14.4 V', 14.4 ** 2 / 2.2, 'W', 'CALC'],
    ['Brake resistor current at 14.4 V', 14.4 / 2.2, 'A', 'CALC'],
    ['Four arms returning into one clamp', 4 * 12 ** 2 / (2 * R), 'W', 'CALC; exceeds one clamp, so all four must share'],
])

# --- margins -----------------------------------------------------------------------------------
write('margins.csv', ['item', 'load', 'limit', 'unit', 'margin_pct', 'status', 'note'], [
    [a, b, c, u, 100 * (1 - b / c), 'OK' if b <= .8 * c else ('TIGHT' if b <= c else 'EXCEEDED'), n] for a, b, c, u, n in [
        ('Battery path, worst corner of every limit at 9.0 V', worst, 65.0, 'A', '65 A target covers motors only; hub must cap the total'),
        ('Battery path, all motors at the 4 A average limit, 9.6 V', 4 * (8 + 2.3 * 6.92 / .9 / 9.6 + 5 * .25 / .85 / 9.6) + 5.1 * 5 / .9 / 9.6, 40.0, 'A', '40 A XT90 continuous planning value'),
        ('Arm XT90PW connector, worst corner', arm_w, 30.0, 'A', '30 A per LCSC listing'),
        ('Motor terminal, worst corner', it_all[1], 10.0, 'A', '10 A CSA; 17.5 A IEC nominal'),
        ('DRV8245 continuous with PWM at 85 C ambient', 4.0, 4.8, 'A', 'depends on the 4 A firmware average limit'),
        ('DRV8245 10 s with PWM at 85 C ambient', it_typ, 7.7, 'A', 'typical regulation limit; worst corner exceeds it'),
        ('DRV8245 10 s with PWM, worst regulation corner', it_all[1], 7.7, 'A', 'needs a stall timeout below 10 s'),
        ('Servo buck output', 2.3, 6.0, 'A', 'DS3235 stall at 7.4 V'),
        ('Servo inductor saturation against high-side limit max', 11.5, 18.0, 'A', 'DS'),
        ('Servo rail maximum against servo maximum', sv[1], 7.4, 'V', 'DS'),
        ('Motor bus clamp voltage against driver absolute maximum', 24.4, 40.0, 'V', 'SMCJ15A at 61.5 A'),
        ('Motor bus clamp voltage against 25 V capacitors', 24.4, 25.0, 'V', 'only at the full 61.5 A surge'),
        ('Encoder connector contact', .02, 3.0, 'A', 'DS JST XH'),
        ('VLOGIC contacts', .125, 2.0, 'A', 'two GH contacts'),
        ('3.3 V regulator', .181, .5, 'A', ''),
        ('Brake resistor against one-arm return power', 12 ** 2 / (2 * R), 14.4 ** 2 / 2.2, 'W', 'power, not energy'),
    ]])

# --- BOM ------------------------------------------------------------------------------------------
import xml.etree.ElementTree as ET  # noqa: E402
net = Path(sys.argv[1]) if len(sys.argv) > 1 else None
if net:
    groups, tps = {}, 0
    for c in ET.parse(net).iter('comp'):
        ref = c.get('ref')
        if ref.startswith('TP'):
            tps += 1
            continue
        q = PARTS.get(ref)
        key = (q.mpn if q else 'DNP', c.findtext('footprint') or '')
        groups.setdefault(key, [q, [], set()])
        groups[key][1].append(ref)
        groups[key][2].add(c.findtext('value'))
    rows, known, missing = [], 0, 0
    for (mpn, fp), (q, refs, vals) in sorted(groups.items(), key=lambda g: g[1][1][0]):
        price = q.price if q else None
        known += (price or 0) * len(refs)
        missing += price is None and mpn != 'DNP'
        rows.append([mpn, q.mfr if q else '', ' '.join(refs), len(refs), 4 * len(refs), ' / '.join(sorted(vals)), fp,
                     q.lcsc if q else '', '' if price is None else price, q.note if q else 'not fitted'])
    write('bom_arm-board_draft-0.2.csv', ['MPN', 'Manufacturer', 'References', 'Qty_per_board', 'Qty_robot', 'Values',
                                          'Footprint', 'LCSC', 'USD_each_qty1', 'Sourcing_note'], rows)
    print(f'known parts cost per board ${known:.2f}; {missing} lines without a price; {tps} test points')
print('ITRIP', it_v, it_all, 'servo', sv, 'clamp', con, coff, 'uvlo', uvr, uvf, 'worst robot', worst, 'arm', arm_w)
