#!/usr/bin/env python3
"""Generates agv_power.kicad_sch (KiCad schematic of the AGV power circuit) and its symbol library.

The drawing is described once below (symbols, parts, wires, labels) on a 2.54 mm grid;
all coordinates are in grid units with y pointing down, as on the KiCad sheet.
"""
import json, os, uuid

U = 2.54
HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = "agv_power"
ROOT = str(uuid.uuid5(uuid.NAMESPACE_DNS, "acc2n-agv-power-root"))
_n = [0]


def uid():
    _n[0] += 1
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"acc2n-agv-power-{_n[0]}"))


def f(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


# ---------------------------------------------------------------- symbols
SYMS = {}


def sym(name, ref, gfx, pins, show_names=False, power=False, lib=None, unit=1, ptype=None):
    """lib/unit: several drawings can be units of one KiCad symbol (relay coil + contact)."""
    SYMS[name] = dict(name=name, ref=ref, gfx=gfx, pins=pins, show_names=show_names, power=power,
                      lib=lib or name, unit=unit, ptype=ptype)


def block(name, ref, w, h, left=(), right=(), top=(), bottom=()):
    """Rectangular block. Each pin is (name, offset along the side)."""
    pins, n = [], 1
    for nm, d in left:
        pins.append((str(n), nm, -(w / 2 + 2), d, "L", 2)); n += 1
    for nm, d in right:
        pins.append((str(n), nm, w / 2 + 2, d, "R", 2)); n += 1
    for nm, d in top:
        pins.append((str(n), nm, d, -(h / 2 + 2), "T", 2)); n += 1
    for nm, d in bottom:
        pins.append((str(n), nm, d, h / 2 + 2, "B", 2)); n += 1
    sym(name, ref, [("rect", -w / 2, -h / 2, w / 2, h / 2)], pins, show_names=True)


two_h = [("1", "1", -2, 0, "L", 1), ("2", "2", 2, 0, "R", 1)]
two_v = [("1", "1", 0, -2, "T", 1), ("2", "2", 0, 2, "B", 1)]
sym("R_H", "R", [("rect", -1, -0.4, 1, 0.4)], two_h)
sym("R_V", "R", [("rect", -0.4, -1, 0.4, 1)], two_v)
sym("FUSE_H", "F", [("rect", -1, -0.4, 1, 0.4), ("line", [(-1, 0), (1, 0)])], two_h)
sym("FUSE_V", "F", [("rect", -0.4, -1, 0.4, 1), ("line", [(0, -1), (0, 1)])], two_v)
sym("C_V", "C", [("line", [(-0.8, -0.2), (0.8, -0.2)]), ("line", [(-0.8, 0.2), (0.8, 0.2)])],
    [("1", "1", 0, -1, "T", 0.8), ("2", "2", 0, 1, "B", 0.8)])
sym("BAT_V", "BT",
    [("line", [(-1, -0.8), (1, -0.8)]), ("line", [(-0.5, -0.3), (0.5, -0.3)]),
     ("line", [(-1, 0.3), (1, 0.3)]), ("line", [(-0.5, 0.8), (0.5, 0.8)]), ("text", "+", -1.6, -1.3, 1.5)],
    [("1", "+", 0, -2, "T", 1.2), ("2", "-", 0, 2, "B", 1.2)])
sym("D_V", "D",
    [("line", [(-0.6, 0.5), (0.6, 0.5), (0, -0.5), (-0.6, 0.5)]), ("line", [(-0.6, -0.5), (0.6, -0.5)])],
    [("1", "K", 0, -2, "T", 1.5), ("2", "A", 0, 2, "B", 1.5)])
sym("ESTOP_NC", "SW",
    [("circle", -1, 0, 0.2), ("circle", 1, 0, 0.2), ("line", [(-0.9, -0.3), (0.9, -0.3)]),
     ("line", [(0, -0.3), (0, -1)]), ("line", [(-0.7, -1), (-0.4, -1.3), (0.4, -1.3), (0.7, -1), (-0.7, -1)])],
    [("1", "1", -2, 0, "L", 0.8), ("2", "2", 2, 0, "R", 0.8)])
sym("COIL_V", "K", [("rect", -1, -1, 1, 1), ("line", [(-1, 1), (1, -1)])],
    [("A1", "A1", 0, -2, "T", 1), ("A2", "A2", 0, 2, "B", 1)], lib="RELAY", unit=1)
sym("CONTACT_H", "K", [("line", [(-1, 0), (0.9, -0.8)]), ("circle", 1, 0, 0.15)],
    [("11", "11", -2, 0, "L", 1), ("14", "14", 2, 0, "R", 1)], lib="RELAY", unit=2)
sym("NMOS", "Q",
    [("circle", 0.1, 0, 1.3), ("line", [(-0.5, -0.8), (-0.5, 0.8)]), ("line", [(-0.2, -0.9), (-0.2, 0.9)]),
     ("line", [(0, -1), (0, -0.6), (-0.2, -0.6)]), ("line", [(0, 1), (0, 0.6), (-0.2, 0.6)])],
    [("1", "G", -2, 0, "L", 1.5), ("2", "D", 0, -2, "T", 1), ("3", "S", 0, 2, "B", 1)])
sym("MOTOR", "M",
    [("circle", 0, 0, 1.6), ("text", "M", 0, 0, 2.0), ("line", [(-2, -1), (-1.25, -1)]), ("line", [(-2, 1), (-1.25, 1)])],
    [("1", "A", -3, -1, "L", 1), ("2", "B", -3, 1, "L", 1)])
sym("GND", "#PWR",
    [("line", [(0, 0), (0, 0.5)]), ("line", [(-0.6, 0.5), (0.6, 0.5)]),
     ("line", [(-0.35, 0.75), (0.35, 0.75)]), ("line", [(-0.1, 1.0), (0.1, 1.0)])],
    [("1", "GND", 0, 0, "B", 0)], power=True)
sym("PWR_FLAG", "#FLG",
    [("line", [(0, 0), (0, -0.5), (-0.6, -0.9), (0, -1.3), (0.6, -0.9), (0, -0.5)])],
    [("1", "pwr", 0, 0, "T", 0)], power=True, ptype="power_out")
block("CONN3", "J", 8, 8, left=[("+12V", -2), ("+5V", 0), ("+3V3", 2)], bottom=[("GND", 0)])
block("BUCK", "U", 8, 4, left=[("VIN", 0)], right=[("VOUT", 0)], bottom=[("GND", 0)])
block("LDO", "U", 8, 4, left=[("VIN", 0)], right=[("VOUT", 0)], bottom=[("GND", 0)])
block("UVLO", "U", 8, 4, left=[("VIN", 0)], right=[("OK", 0)], bottom=[("GND", 0)])
block("DRIVER", "U", 10, 12, left=[("PWM", -3), ("DIR", -1), ("EN", 1), ("BRK", 3)],
      right=[("OUTA", -1), ("OUTB", 1)], top=[("VM", 0)], bottom=[("GND", 0)])
block("SAFETY", "U", 14, 10, left=[("PRE_EN", -3), ("MAIN_EN", -1), ("UV_OK", 1), ("SAFE", 3)],
      right=[("PRE_GATE", -3), ("MAIN_GATE", -1), ("BRK", 1)], bottom=[("GND", 0)])
block("ESP32", "U", 12, 16, left=[("3V3", -6)],
      right=[("PRE_EN", -6), ("MAIN_EN", -4), ("DRV_EN", -2), ("PWM_L", 0), ("DIR_L", 2), ("PWM_R", 4), ("DIR_R", 6)],
      bottom=[("GND", 0)])

# ---------------------------------------------------------------- drawing
PARTS, WIRES, JUNCS, LABELS, TEXTS = [], [], [], [], []
_pwr = [0]


def part(symname, ref, value, x, y, ref_at=(0, -2), val_at=(0, 2)):
    PARTS.append(dict(sym=symname, ref=ref, value=value, x=x, y=y, ref_at=ref_at, val_at=val_at))


def pin(symname, x, y, pname):
    for num, nm, dx, dy, side, ln in SYMS[symname]["pins"]:
        if nm == pname:
            return (x + dx, y + dy)
    raise KeyError(pname)


def wire(*pts):
    for a, b in zip(pts, pts[1:]):
        assert a[0] == b[0] or a[1] == b[1], (a, b)
        WIRES.append((a, b))


def junc(x, y):
    JUNCS.append((x, y))


def label(name, x, y):
    LABELS.append((name, x, y))


def text(s, x, y, size=1.5):
    TEXTS.append((s, x, y, size))


def gnd(x, y):
    _pwr[0] += 1
    PARTS.append(dict(sym="GND", ref=f"#PWR{_pwr[0]:02d}", value="GND", x=x, y=y, ref_at=None, val_at=(0, 2)))


def stub_in(x, y, name, length=7):
    """wire arriving at a left-hand pin, with a net label on it"""
    wire((x - length, y), (x, y))
    label(name, x - length, y)


def stub_out(x, y, name, length=3):
    """wire leaving a right-hand pin, ending in a net label"""
    wire((x, y), (x + length, y))
    label(name, x + length, y)


# ---- battery and main fuse
part("BAT_V", "BT1", "7S Li-ion 25.9 V 20 Ah", 10, 26, ref_at=(-4, -1.5), val_at=(1, 6))
gnd(10, 28)
wire((10, 28), (6, 28))
_pwr[0] += 1
PARTS.append(dict(sym="PWR_FLAG", ref="#FLG01", value="PWR_FLAG", x=6, y=28, ref_at=None, val_at=(0, -2.2), hide_val=True))
part("FUSE_H", "F1", "40 A", 16, 20)
wire((10, 24), (10, 20), (14, 20))
wire((18, 20), (48, 20))
label("VMAIN", 19, 20)

# ---- logic branch: F2, 12 V and 5 V bucks, 3.3 V LDO
junc(24, 20)
wire((24, 20), (24, 40), (26, 40))
part("FUSE_H", "F2", "5 A", 28, 40)
wire((30, 40), (38, 40))
label("VLOGIC", 30.5, 40)
part("BUCK", "U1", "Buck 24 V to 12 V, 3 A", 44, 40, ref_at=(0, -3), val_at=(8, 3.2))
gnd(44, 44)
stub_out(50, 40, "+12V")
text("camera gimbal, WiFi and LoRa radios (2.0 A)", 57, 40.4, 1.27)
junc(34, 40)
wire((34, 40), (34, 52), (38, 52))
part("BUCK", "U2", "Buck 24 V to 5 V, 3 A", 44, 52, ref_at=(0, -3), val_at=(8, 3.2))
gnd(44, 56)
wire((50, 52), (60, 52))
label("+5V", 50.5, 52)
part("LDO", "U3", "LDO 5 V to 3.3 V, 1 A", 66, 52, ref_at=(0, -3), val_at=(8, 3.2))
gnd(66, 56)
stub_out(72, 52, "+3V3")
text("5 V: 2 LIDAR, 6 encoders, 2 HX711, current monitor (0.8 A)", 50, 47.2, 1.27)
text("3.3 V: ESP32, IMU (0.4 A)", 79, 52.4, 1.27)

# ---- E-stop safety loop and contactor coils
junc(34, 52)
wire((34, 52), (34, 66), (38, 66))
part("ESTOP_NC", "SW1", "E-STOP mushroom, NC", 40, 66, ref_at=(0, -2.2), val_at=(0, 1.6))
wire((42, 66), (64, 66), (64, 70))
label("SAFE_24V", 51, 66)
junc(48, 66)
wire((48, 66), (48, 70))
for x, k, kv, d, q, g in ((48, "K1", "precharge", "D1", "Q1", "PRE_GATE"), (64, "K2", "main 40 A", "D2", "Q2", "MAIN_GATE")):
    part("COIL_V", k, kv, x, 72, ref_at=(-3, -0.3), val_at=(-4, 1))
    part("D_V", d, "flyback", x + 4, 72, ref_at=(2.2, -0.3), val_at=(2.6, 1))
    wire((x, 70), (x + 4, 70))
    wire((x, 74), (x + 4, 74))
    wire((x, 74), (x, 76))
    part("NMOS", q, "low-side", x, 78, ref_at=(3, -0.3), val_at=(3.6, 1))
    gnd(x, 80)
    stub_in(x - 2, 78, g, 7)
text("K1 = precharge relay, K2 = main contactor (40 A contacts), 24 V coils", 38, 84.5, 1.27)

# ---- precharge and main contactor onto the motor bus
junc(40, 20)
wire((40, 20), (40, 12), (44, 12))
part("R_H", "R1", "10 R precharge", 46, 12)
wire((48, 12), (52, 12))
part("CONTACT_H", "K1", "precharge", 54, 12)
wire((56, 12), (62, 12), (62, 20))
part("CONTACT_H", "K2", "main 40 A", 50, 20)
wire((52, 20), (182, 20))
junc(62, 20)
label("VBUS", 76, 20)
junc(68, 20)
wire((68, 20), (68, 22))
part("C_V", "C1", "4700 uF 50 V", 68, 23, ref_at=(2, -0.6), val_at=(4.2, 0.9))
gnd(68, 24)
junc(82, 20)
wire((82, 20), (82, 22))
part("R_V", "R2", "2k2 bleed", 82, 24, ref_at=(2, -0.6), val_at=(3.4, 0.9))
gnd(82, 26)

# ---- six motor channels: fuse, H-bridge driver, hub motor
wire((182, 20), (182, 54), (100, 54))
chan = 0
for row, (cy, side) in enumerate(((38, "L"), (72, "R"))):
    for cx in (100, 132, 164):
        chan += 1
        top = 20 if row == 0 else 54
        if not (row == 1 and cx == 100):
            junc(cx, top)
        fy = cy - 12
        wire((cx, top), (cx, fy - 2))
        part("FUSE_V", f"F1{chan}", "10 A", cx, fy, ref_at=(2.2, -0.6), val_at=(2.2, 0.9))
        wire((cx, fy + 2), (cx, cy - 8))
        part("DRIVER", f"U1{chan}", "H-bridge 24 V 15 A", cx, cy, ref_at=(4.5, -7), val_at=(5.5, 7.2))
        gnd(cx, cy + 8)
        stub_in(cx - 7, cy - 3, f"PWM_{side}", 6)
        stub_in(cx - 7, cy - 1, f"DIR_{side}", 6)
        stub_in(cx - 7, cy + 1, "DRV_EN", 6)
        stub_in(cx - 7, cy + 3, "BRK", 6)
        part("MOTOR", f"M{chan}", "hub motor 24 V 100 W", cx + 12, cy, ref_at=(0, -2.6), val_at=(0, 2.8))
        wire((cx + 7, cy - 1), (cx + 9, cy - 1))
        wire((cx + 7, cy + 1), (cx + 9, cy + 1))
text("LEFT SIDE: M1, M2, M3", 100, 23.5, 1.8)
text("RIGHT SIDE: M4, M5, M6", 100, 57.5, 1.8)

# ---- controller, under-voltage lockout, safety logic
part("ESP32", "U4", "ESP32", 24, 104, ref_at=(0, -9), val_at=(-2, 9.2))
gnd(24, 114)
stub_in(16, 98, "+3V3", 6)
for i, nm in enumerate(("PRE_EN", "MAIN_EN", "DRV_EN", "PWM_L", "DIR_L", "PWM_R", "DIR_R")):
    stub_out(32, 98 + 2 * i, nm)
part("UVLO", "U5", "Comparator: off < 21 V, on > 23 V", 62, 98, ref_at=(0, -3), val_at=(10, 3.2))
gnd(62, 102)
stub_in(56, 98, "VMAIN", 6)
stub_out(68, 98, "UV_OK")
part("SAFETY", "U6", "Safety logic", 104, 104, ref_at=(0, -6), val_at=(5, 6.2))
gnd(104, 111)
stub_in(95, 101, "PRE_EN", 7)
stub_in(95, 103, "MAIN_EN", 7)
stub_in(95, 105, "UV_OK", 7)
stub_in(95, 107, "SAFE_24V", 7)
stub_out(113, 101, "PRE_GATE")
stub_out(113, 103, "MAIN_GATE")
stub_out(113, 105, "BRK")
part("CONN3", "J1", "M12 connectors to subsystems", 64, 112, ref_at=(0, -5), val_at=(9, 5.2))
gnd(64, 118)
stub_in(58, 110, "+12V", 6)
stub_in(58, 112, "+5V", 6)
stub_in(58, 114, "+3V3", 6)
text("PRE_GATE = PRE_EN and UV_OK\nMAIN_GATE = MAIN_EN and UV_OK\nBRK = (SAFE_24V dead) or (not UV_OK): drivers short the motors (dynamic brake)", 124, 104, 1.27)

text("ACC2N_AGV_0.1a  -  POWER CIRCUIT  (Electrical / Electronics)", 10, 6, 3)
text("Rails are taken before the contactor: the E-stop cuts motor power only, the ESP32 and radios stay on.", 10, 9, 1.5)
text("Hub motors are brushless; shown and simulated as 24 V DC motors with H-bridge drivers (see README).", 130, 112, 1.27)

SHEET = (233, 165)  # A2 in grid units (594 x 420 mm)
DX, DY = 22, 20      # move the whole drawing to the middle of the sheet
for p in PARTS:
    p["x"] += DX; p["y"] += DY
WIRES[:] = [((a[0] + DX, a[1] + DY), (b[0] + DX, b[1] + DY)) for a, b in WIRES]
JUNCS[:] = [(x + DX, y + DY) for x, y in JUNCS]
LABELS[:] = [(n, x + DX, y + DY) for n, x, y in LABELS]
TEXTS[:] = [(t, x + DX, y + DY, sz) for t, x, y, sz in TEXTS]


# ---------------------------------------------------------------- KiCad writer
FONT = "(effects (font (size 1.27 1.27)))"
HIDE = "(effects (font (size 1.27 1.27)) hide)"
STROKE = "(stroke (width 0.254) (type default))"
ANG = {"L": 0, "R": 180, "T": 270, "B": 90}


def lib_symbol(units, prefix="AGV:"):
    s = units[0]
    n = s["lib"]
    o = [f'(symbol "{prefix}{n}"' + (" (power)" if s["power"] else "")]
    o.append(" (pin_numbers hide)")
    o.append(" (pin_names (offset 0.508))" if s["show_names"] else " (pin_names (offset 0) hide)")
    o.append(" (exclude_from_sim no) (in_bom yes) (on_board yes)")
    o.append(f' (property "Reference" "{s["ref"]}" (at 0 5.08 0) {HIDE if s["power"] else FONT})')
    o.append(f' (property "Value" "{n}" (at 0 -5.08 0) {FONT})')
    o.append(f' (property "Footprint" "" (at 0 0 0) {HIDE})')
    o.append(f' (property "Datasheet" "" (at 0 0 0) {HIDE})')
    o.append(f' (property "Description" "" (at 0 0 0) {HIDE})')
    for s in units:
      o.append(f' (symbol "{n}_{s["unit"]}_1"')
      for g in s["gfx"]:
        if g[0] == "rect":
            _, x1, y1, x2, y2 = g
            o.append(f"  (rectangle (start {f(x1*U)} {f(-y1*U)}) (end {f(x2*U)} {f(-y2*U)}) {STROKE} (fill (type none)))")
        elif g[0] == "line":
            pts = " ".join(f"(xy {f(x*U)} {f(-y*U)})" for x, y in g[1])
            o.append(f"  (polyline (pts {pts}) {STROKE} (fill (type none)))")
        elif g[0] == "circle":
            _, x, y, r = g
            o.append(f"  (circle (center {f(x*U)} {f(-y*U)}) (radius {f(r*U)}) {STROKE} (fill (type none)))")
        elif g[0] == "text":
            _, t, x, y, sz = g
            o.append(f'  (text "{t}" (at {f(x*U)} {f(-y*U)} 0) (effects (font (size {f(sz)} {f(sz)}))))')
      ptype = s["ptype"] or ("power_in" if s["power"] else "passive")
      for num, nm, dx, dy, side, ln in s["pins"]:
        o.append(f'  (pin {ptype} line (at {f(dx*U)} {f(-dy*U)} {ANG[side]}) (length {f(ln*U)})'
                 f' (name "{nm}" {FONT}) (number "{num}" {FONT}))')
      o.append(" )")
    o.append(")")
    return "\n".join("  " + l for l in o)


def lib_groups():
    g = {}
    for s in SYMS.values():
        g.setdefault(s["lib"], []).append(s)
    return [sorted(v, key=lambda s: s["unit"]) for v in g.values()]


def instance(p):
    s = SYMS[p["sym"]]
    x, y = p["x"] * U, p["y"] * U
    o = [f'(symbol (lib_id "AGV:{s["lib"]}") (at {f(x)} {f(y)} 0) (unit {s["unit"]})',
         f' (exclude_from_sim no) (in_bom {"no" if s["power"] else "yes"}) (on_board yes) (dnp no) (uuid "{uid()}")']
    if p["ref_at"] is None:
        o.append(f' (property "Reference" "{p["ref"]}" (at {f(x)} {f(y)} 0) {HIDE})')
    else:
        o.append(f' (property "Reference" "{p["ref"]}" (at {f(x+p["ref_at"][0]*U)} {f(y+p["ref_at"][1]*U)} 0) {FONT})')
    o.append(f' (property "Value" "{p["value"]}" (at {f(x+p["val_at"][0]*U)} {f(y+p["val_at"][1]*U)} 0) {HIDE if p.get("hide_val") else FONT})')
    o.append(f' (property "Footprint" "" (at {f(x)} {f(y)} 0) {HIDE})')
    o.append(f' (property "Datasheet" "" (at {f(x)} {f(y)} 0) {HIDE})')
    o.append(f' (property "Description" "" (at {f(x)} {f(y)} 0) {HIDE})')
    for num, *_ in s["pins"]:
        o.append(f' (pin "{num}" (uuid "{uid()}"))')
    o.append(f' (instances (project "{PROJECT}" (path "/{ROOT}" (reference "{p["ref"]}") (unit {s["unit"]}))))')
    o.append(")")
    return "\n".join(" " + l for l in o)


def write_kicad():
    o = ['(kicad_sch (version 20231120) (generator "eeschema") (generator_version "8.0")',
         f' (uuid "{ROOT}")', ' (paper "A2")',
         ' (title_block (title "ACC2N_AGV_0.1a - AGV power circuit") (rev "0.1a")'
         ' (company "Accidental Nerds - Electrical / Electronics"))',
         " (lib_symbols"]
    o += [lib_symbol(g) for g in lib_groups()]
    o.append(" )")
    for x, y in JUNCS:
        o.append(f' (junction (at {f(x*U)} {f(y*U)}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))')
    for (x1, y1), (x2, y2) in WIRES:
        o.append(f' (wire (pts (xy {f(x1*U)} {f(y1*U)}) (xy {f(x2*U)} {f(y2*U)})) (stroke (width 0) (type default)) (uuid "{uid()}"))')
    for t, x, y, sz in TEXTS:
        esc = t.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
        o.append(f' (text "{esc}" (exclude_from_sim no) (at {f(x*U)} {f(y*U)} 0)'
                 f' (effects (font (size {f(sz)} {f(sz)})) (justify left bottom)) (uuid "{uid()}"))')
    for n, x, y in LABELS:
        o.append(f' (label "{n}" (at {f(x*U)} {f(y*U)} 0) (fields_autoplaced yes)'
                 f' (effects (font (size 1.27 1.27)) (justify left bottom)) (uuid "{uid()}"))')
    o += [instance(p) for p in PARTS]
    o.append(' (sheet_instances (path "/" (page "1")))')
    o.append(")")
    with open(os.path.join(HERE, PROJECT + ".kicad_sch"), "w") as fh:
        fh.write("\n".join(o) + "\n")
    with open(os.path.join(HERE, PROJECT + ".kicad_pro"), "w") as fh:
        json.dump({"meta": {"filename": PROJECT + ".kicad_pro", "version": 1}}, fh, indent=2)
    # the symbols as a project library, so KiCad can find 'AGV' when editing
    with open(os.path.join(HERE, "AGV.kicad_sym"), "w") as fh:
        fh.write('(kicad_symbol_lib (version 20231120) (generator "kicad_symbol_editor") (generator_version "8.0")\n')
        fh.write("\n".join(lib_symbol(g, prefix="") for g in lib_groups()))
        fh.write("\n)\n")
    with open(os.path.join(HERE, "sym-lib-table"), "w") as fh:
        fh.write('(sym_lib_table\n  (version 7)\n  (lib (name "AGV")(type "KiCad")(uri "${KIPRJMOD}/AGV.kicad_sym")(options "")(descr "AGV power circuit symbols"))\n)\n')


# ---------------------------------------------------------------- checks and preview
def on_wire(p):
    for (x1, y1), (x2, y2) in WIRES:
        if min(x1, x2) <= p[0] <= max(x1, x2) and min(y1, y2) <= p[1] <= max(y1, y2):
            return True
    return False


def check():
    ends = {}
    for a, b in WIRES:
        for p in (a, b):
            ends[p] = ends.get(p, 0) + 1
    pins = {}
    for p in PARTS:
        for num, nm, dx, dy, side, ln in SYMS[p["sym"]]["pins"]:
            pins[(p["x"] + dx, p["y"] + dy)] = f'{p["ref"]}.{nm}'
    bad = 0
    for pos, name in pins.items():
        if not name.startswith("#PWR") and not on_wire(pos) and list(pins).count(pos) < 2:
            print("UNCONNECTED PIN", name, pos); bad += 1
    for pos, name in pins.items():
        if name.startswith("#PWR") and not on_wire(pos) and sum(1 for q in pins if q == pos) < 1:
            print("FLOATING GND", pos); bad += 1
    for e, c in ends.items():
        labelled = any(e in (a, b) and on_seg((lx, ly), a, b) for a, b in WIRES for _, lx, ly in LABELS)
        if c == 1 and e not in pins and not labelled:
            mid = sum(1 for (a, b) in WIRES if e not in (a, b) and on_seg(e, a, b))
            if not mid:
                print("DANGLING WIRE END", e); bad += 1
    for n, x, y in LABELS:
        if not on_wire((x, y)):
            print("LABEL OFF WIRE", n, (x, y)); bad += 1
    for j in JUNCS:
        if not on_wire(j):
            print("JUNCTION OFF WIRE", j); bad += 1
    # T-connections without a junction dot
    for e in list(ends) + list(pins):
        for a, b in WIRES:
            if e not in (a, b) and on_seg(e, a, b) and e not in JUNCS:
                print("MISSING JUNCTION", e); bad += 1
    print("checks:", "OK" if not bad else f"{bad} problem(s)", f"- {len(PARTS)} parts, {len(WIRES)} wires, {len(LABELS)} labels")


def on_seg(p, a, b):
    return min(a[0], b[0]) <= p[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])


def preview():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle
    fig, ax = plt.subplots(figsize=(SHEET[0] / 7.2, SHEET[1] / 7.2))
    k = 72 / 7.2 / 2.54  # points per mm on this figure
    for (x1, y1), (x2, y2) in WIRES:
        ax.plot([x1, x2], [y1, y2], color="#0a7d00", lw=1.2)
    for x, y in JUNCS:
        ax.add_patch(Circle((x, y), 0.2, color="#0a7d00"))
    for p in PARTS:
        s = SYMS[p["sym"]]
        X, Y = p["x"], p["y"]
        for g in s["gfx"]:
            if g[0] == "rect":
                _, x1, y1, x2, y2 = g
                ax.add_patch(Rectangle((X + x1, Y + y1), x2 - x1, y2 - y1, fill=s["show_names"], fc="#fffbe0", ec="#8a1c1c", lw=1.3))
            elif g[0] == "line":
                ax.plot([X + a for a, _ in g[1]], [Y + b for _, b in g[1]], color="#8a1c1c", lw=1.3)
            elif g[0] == "circle":
                ax.add_patch(Circle((X + g[1], Y + g[2]), g[3], fill=False, ec="#8a1c1c", lw=1.3))
            elif g[0] == "text":
                ax.text(X + g[2], Y + g[3], g[1], ha="center", va="center", fontsize=g[4] * k * 1.3, color="#8a1c1c")
        for num, nm, dx, dy, side, ln in s["pins"]:
            ex = {"L": (ln, 0), "R": (-ln, 0), "T": (0, ln), "B": (0, -ln)}[side]
            ax.plot([X + dx, X + dx + ex[0]], [Y + dy, Y + dy + ex[1]], color="#8a1c1c", lw=1.3)
            if s["show_names"]:
                tx, ty = X + dx + ex[0], Y + dy + ex[1]
                kw = {"L": dict(ha="left", va="center"), "R": dict(ha="right", va="center"),
                      "T": dict(ha="center", va="top"), "B": dict(ha="center", va="bottom")}[side]
                off = {"L": (0.3, 0), "R": (-0.3, 0), "T": (0, 0.3), "B": (0, -0.3)}[side]
                ax.text(tx + off[0], ty + off[1], nm, fontsize=1.27 * k * 1.15, color="#00627a", **kw)
        if p["ref_at"] is not None:
            ax.text(X + p["ref_at"][0], Y + p["ref_at"][1], p["ref"], ha="center", va="center", fontsize=1.27 * k * 1.3, color="#00627a")
        if not s["power"]:
            ax.text(X + p["val_at"][0], Y + p["val_at"][1], p["value"], ha="center", va="center", fontsize=1.27 * k * 1.3, color="#00627a")
    for n, x, y in LABELS:
        ax.text(x, y - 0.15, n, ha="left", va="bottom", fontsize=1.27 * k * 1.3, color="#1a1a1a")
    for t, x, y, sz in TEXTS:
        ax.text(x, y, t, ha="left", va="bottom", fontsize=sz * k * 1.3, color="#1b3a8a", linespacing=1.4)
    ax.add_patch(Rectangle((4, 4), SHEET[0] - 8, SHEET[1] - 8, fill=False, ec="0.5", lw=1))
    ax.set_xlim(0, SHEET[0]); ax.set_ylim(SHEET[1], 0)
    ax.set_aspect("equal"); ax.axis("off")
    fig.subplots_adjust(0, 0, 1, 1)
    out = os.path.join(HERE, "preview.png")
    fig.savefig(out, dpi=80, facecolor="white")
    print("wrote", out)


if __name__ == "__main__":
    import sys
    write_kicad()
    check()
    if "--preview" in sys.argv:   # quick look without KiCad (needs matplotlib)
        preview()
