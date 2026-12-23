#!/usr/bin/env python3
"""Generate the interactive Falstad CircuitJS version of the AGV power circuit.

Writes agv_power_falstad.txt (File > Open File... in https://www.falstad.com/circuit/).
This is a reduced model for live demonstration: two motor channels (one per side)
instead of six.  The full six-motor circuit and the measured results are in ../sim.
"""
import sys, os
from xml.sax.saxutils import quoteattr

E = []          # elements, in file order (index matters for sliders and scopes)
IDX = {}        # name -> element index

def el(tag, x1, y1, x2, y2, name=None, **a):
    for v in (x1, y1, x2, y2):
        assert tag == 'x' or v % 16 == 0, (tag, x1, y1, x2, y2)
    a = {k.rstrip('_'): v for k, v in a.items()}
    a.setdefault('f', 0)
    E.append((tag, (x1, y1, x2, y2), a))
    if name:
        IDX[name] = len(E) - 1
    return len(E) - 1

def wire(x1, y1, x2, y2): el('w', x1, y1, x2, y2)
def gnd(x, y): el('g', x, y, x, y + 16)
def lab(x, y, name, d='r', n=32):
    dx, dy = {'r': (n, 0), 'l': (-n, 0), 'u': (0, -n), 'd': (0, n)}[d]
    el('ln', x, y, x + dx, y + dy, te=name)
def text(x, y, s, size=14, color=None):
    a = dict(si=size, te=s)
    if color: a['co'] = color
    el('x', x, y, x + 16, y, **a)
def res(x1, y1, x2, y2, r): el('r', x1, y1, x2, y2, r=r)

BLUE = '#3050c0'

# ---------------------------------------------------------------- power path
text(64, 32, 'ACC2N_AGV_0.1a  power circuit  (interactive model: one motor per side)', 22)
text(64, 64, 'Click PRE_EN, MAIN_EN and DRV_EN to H. Set DIR_L and DIR_R. Move the Speed slider. Click E-STOP.', 14, BLUE)

text(64, 112, 'BATTERY, MAIN FUSE, PRECHARGE, CONTACTOR', 14, BLUE)
el('v', 96, 368, 96, 272, 'BT', wf=0, maxv=25.9, ir=0.05)
gnd(96, 368)
text(24, 424, 'Battery 7S Li-ion, 25.9 V', 12)
el('Fuse', 96, 272, 192, 272, 'F1', re=0.002, i2=4800)
text(112, 240, 'F1 40 A', 12)
lab(192, 272, 'VMAIN', 'd')
wire(192, 272, 288, 272)
wire(192, 272, 192, 176)
res(192, 176, 288, 176, 10)
text(208, 144, 'R1 10 Ω', 12)
el('rl', 288, 176, 352, 176, 'K1', mo='k24')
el('rl', 288, 272, 352, 272, 'K2', mo='k24')
text(368, 152, 'K1 precharge relay', 12)
text(280, 344, 'K2 main contactor', 12)
NO = 16     # the throw that closes when the coil is energised is at y+16
wire(352, 176 + NO, 448, 176 + NO)
wire(352, 272 + NO, 448, 272 + NO)
wire(448, 176 + NO, 448, 272 + NO)
wire(448, 288, 512, 288)
wire(512, 288, 608, 288)
el('c', 512, 288, 512, 384, 'C1', c=0.0047, iv=0)
gnd(512, 384)
text(496, 424, 'C1', 12)
res(608, 288, 608, 384, 2200)
gnd(608, 384)
wire(608, 288, 624, 288)
lab(624, 288, 'VBUS', 'r')
# coils
lab(288, 208, 'SAFE', 'l')
lab(352, 208, 'K1D', 'r')
lab(288, 304, 'SAFE', 'l')
lab(352, 304, 'K2D', 'r')

# ---------------------------------------------------------------- rails
text(64, 464, 'ELECTRONICS RAILS (stay on when the E-stop is pressed)', 14, BLUE)
lab(96, 528, 'VMAIN', 'l')
el('Fuse', 96, 528, 192, 528, 'F2', re=0.01, i2=75)
text(112, 496, 'F2 5 A', 12)
lab(192, 528, 'VLOGIC', 'u')
wire(192, 528, 256, 528)
el('VCVS', 256, 528, 352, 528, 'U1', ic=1, ex='min(12,max(0,a-1.5))')
gnd(352, 560)
wire(352, 528, 432, 528)
res(432, 528, 432, 624, 6)
gnd(432, 624)
lab(432, 528, '+12V', 'r')
text(256, 492, 'U1 buck 12 V', 12)
wire(192, 528, 192, 704)
wire(192, 704, 256, 704)
el('VCVS', 256, 704, 352, 704, 'U2', ic=1, ex='min(5,max(0,a-1.5))')
gnd(352, 736)
wire(352, 704, 432, 704)
res(432, 704, 432, 800, 6.25)
gnd(432, 800)
lab(432, 704, '+5V', 'u')
text(256, 664, 'U2 buck 5 V', 12)
wire(432, 704, 512, 704)
el('VCVS', 512, 704, 608, 704, 'U3', ic=1, ex='min(3.3,max(0,a-0.3))')
gnd(608, 736)
wire(608, 704, 688, 704)
res(688, 704, 688, 800, 8.25)
gnd(688, 800)
lab(688, 704, '+3V3', 'r')
text(512, 664, 'U3 LDO 3.3 V', 12)
# input current of the two buck converters (constant power, 90 % efficient)
lab(256, 896, 'VLOGIC', 'l')
el('VCCS', 256, 896, 352, 896, 'UI', ic=1, ex='33.3/max(a,8)*step(a-8)')
gnd(352, 896)
wire(352, 928, 352, 960)
lab(352, 960, 'VLOGIC', 'l')
text(400, 900, 'input current of U1 + U2', 12)
text(400, 918, '(33 W, constant power)', 12)

# ---------------------------------------------------------------- safety loop
text(784, 112, 'SAFETY LOOP AND UNDER-VOLTAGE CUT-OFF', 14, BLUE)
lab(800, 176, 'VLOGIC', 'l')
el('s', 800, 176, 896, 176, 'ESTOP', p=0)
text(800, 144, 'E-STOP (click)', 12, '#c02020')
lab(896, 176, 'SAFE', 'r')
res(896, 176, 896, 272, 40000)
res(896, 272, 896, 368, 10000)
gnd(896, 368)
lab(896, 272, 'SAFE_S', 'r')
wire(896, 272, 848, 272)                         # filter capacitors on the sense lines
el('c', 848, 272, 848, 368, c=2.2e-7, iv=0)
gnd(848, 368)

lab(1072, 176, 'VMAIN', 'u')
res(1072, 176, 1072, 272, 90000)
res(1072, 272, 1072, 368, 10000)
gnd(1072, 368)
wire(1072, 272, 1024, 272)
el('c', 1024, 272, 1024, 368, c=2.2e-6, iv=0)
gnd(1024, 368)
el('Schmitt', 1072, 272, 1168, 272, 'UV', lt=2.1, ut=2.3, lon=5, loff=0)
lab(1168, 272, 'UV_OK', 'r')
text(1184, 308, 'battery OK:', 12)
text(1184, 326, 'off < 21 V, on > 23 V', 12)

# coil drivers
for y, gate, drain, nm in ((208, 'PRE_G', 'K1D', 'Q1'), (336, 'MAIN_G', 'K2D', 'Q2')):
    lab(1328, y, gate, 'l')
    el('f', 1328, y, 1376, y, nm, mo='pwr')
    gnd(1376, y + 16)
    wire(1376, y - 16, 1376, y - 32)
    lab(1376, y - 32, drain, 'u')
    el('d', 1376, y - 32, 1472, y - 32, mo='default')
    lab(1472, y - 32, 'SAFE', 'r')

# ---------------------------------------------------------------- control logic
text(784, 464, 'CONTROL (the ESP32 outputs are the clickable H/L inputs)', 14, BLUE)
def gate(tag, x, y, a, b, out, name=None):
    """2-input gate; a/b are net names, or ('L', label) for a clickable input"""
    el(tag, x, y, x + 96, y, name, in_=2)
    for yy, s in ((y - 16, a), (y + 16, b)):
        if isinstance(s, tuple):
            el('L', x, yy, x - 64, yy, s[1])
            text(x - 176, yy + 4, s[1], 12)
        else:
            lab(x, yy, s, 'l')
    if out:
        lab(x + 96, y, out, 'r')

gate('And', 992, 528, ('L', 'PRE_EN'), 'UV_OK', 'PRE_G')
# main contactor: commanded, battery OK, and bus already precharged
gate('And', 992, 640, ('L', 'MAIN_EN'), 'UV_OK', None)
wire(1088, 640, 1152, 640)
el('And', 1152, 656, 1248, 656, in_=2)
lab(1152, 672, 'BUS_OK', 'd')
lab(1248, 656, 'MAIN_G', 'r')
# safety loop alive and battery OK; otherwise brake
gate('And', 992, 768, 'SAFE_S', 'UV_OK', None)
wire(1088, 768, 1152, 768)
lab(1152, 768, 'OKS', 'u')
el('I', 1152, 768, 1248, 768)
lab(1248, 768, 'BRK', 'r')
# drivers run only when enabled, safe, and the main contactor is commanded closed
gate('And', 992, 864, ('L', 'DRV_EN'), 'OKS', None)
wire(1088, 864, 1152, 864)
el('And', 1152, 880, 1248, 880, in_=2)
lab(1152, 896, 'MAIN_D', 'd')
lab(1248, 880, 'RUN', 'r')
# MAIN_D = MAIN_G delayed about 10 ms, so the drivers start only after the contactor has closed
wire(1376, 880, 1376, 832)
lab(1376, 832, 'MAIN_G', 'u')
el('d', 1472, 832, 1376, 832, mo='default')    # fast turn-off: no delay when MAIN_G drops
wire(1472, 832, 1472, 880)
res(1376, 880, 1472, 880, 10000)
el('c', 1472, 880, 1472, 976, c=1e-6, iv=0)
gnd(1472, 976)
el('Schmitt', 1472, 880, 1568, 880, lt=1.66, ut=3.33, lon=5, loff=0)
lab(1568, 880, 'MAIN_D', 'r')
text(1504, 940, 'on delay 10 ms', 12)

# bus precharged comparator: bus voltage above 95 % of battery voltage
text(784, 992, 'BUS PRECHARGED?  (on when the bus reaches 95 % of battery voltage)', 14, BLUE)
lab(832, 1040, 'VBUS', 'u')
res(832, 1040, 832, 1136, 90000)
res(832, 1136, 832, 1232, 10000)
gnd(832, 1232)
lab(832, 1136, 'VBUS_S', 'r')
wire(832, 1136, 784, 1136)
el('c', 784, 1136, 784, 1232, c=1e-6, iv=0)
gnd(784, 1232)
lab(976, 1040, 'VMAIN', 'u')
res(976, 1040, 976, 1136, 95300)
res(976, 1136, 976, 1232, 10000)
gnd(976, 1232)
wire(976, 1136, 1024, 1136)
el('c', 1024, 1136, 1024, 1232, c=1e-6, iv=0)
gnd(1024, 1232)
lab(1024, 1136, 'VREF_S', 'r')
# comparator with memory: turns on when the bus passes 95 % of battery voltage, then stays on
# until the bus falls about 10 V below it (so a brief dip does not drop the contactor)
lab(1232, 1136, 'VBUS_S', 'l')
lab(1232, 1168, 'VREF_S', 'l')
el('VCVS', 1232, 1136, 1328, 1136, 'BUSCMP', ic=2, ex='5*step(a-b+0.2*lastoutput)+0.01')
gnd(1328, 1168)
lab(1328, 1136, 'BUS_OK', 'd', 48)

# speed command
text(1328, 560, 'SPEED COMMAND', 14, BLUE)
text(1328, 580, '0 to 5 V = 0 to 100 % duty', 12)
el('pt', 1424, 624, 1424, 752, 'POT', ma=10000, po=0.0, sl='Speed (PWM duty)')
gnd(1424, 624)
lab(1424, 752, '+5V', 'd')
lab(1440, 688, 'DUTY', 'r')

# soft start: the duty the drivers see ramps up over about 0.1 s after RUN goes high
text(1440, 1040, 'SOFT START', 14, BLUE)
lab(1456, 1088, 'RUN', 'u')
res(1456, 1088, 1552, 1088, 10000)
el('c', 1552, 1088, 1552, 1184, c=4.7e-6, iv=0)
gnd(1552, 1184)
lab(1552, 1088, 'SS', 'r')
lab(1456, 1264, 'DUTY', 'l')
lab(1456, 1296, 'SS', 'l')
el('VCVS', 1456, 1264, 1552, 1264, 'SSMUL', ic=2, ex='a*b/5+0.001')
gnd(1552, 1296)
lab(1552, 1264, 'DUTY_E', 'r')
text(1440, 1236, 'DUTY_E = DUTY x SS / 5', 12)

# ---------------------------------------------------------------- motor channels
def bridge(ox, oy, s, title):
    text(ox, oy - 48, title, 14, BLUE)
    lab(ox, oy, 'VBUS', 'l')
    el('Fuse', ox, oy, ox + 96, oy, 'FM' + s, re=0.005, i2=300)
    text(ox + 16, oy - 20, '10 A', 12)
    lab(ox + 96, oy, 'VF_' + s, 'r')
    xa, xb = ox + 176, ox + 400
    lab(xa, oy + 16, 'VM_' + s, 'u')
    wire(xa, oy + 16, xb, oy + 16)
    # H-bridge: each MOSFET is shown as a voltage-controlled switch (20 mΩ when on)
    for x, leg in ((xa, 'A'), (xb, 'B')):
        wire(x, oy + 16, x, oy + 32)
        el('as', x, oy + 32, x, oy + 96, 'QH' + leg + s, ron=0.02, roff=1e7, th=2.5)
        lab(x - 16, oy + 64, 'H%s_%s' % (leg, s), 'l')
        wire(x, oy + 96, x, oy + 112)
        wire(x, oy + 112, x, oy + 128)
        el('as', x, oy + 128, x, oy + 192, 'QL' + leg + s, ron=0.02, roff=1e7, th=2.5)
        lab(x - 16, oy + 160, 'L%s_%s' % (leg, s), 'l')
        gnd(x, oy + 192)
    el('DCMotor', xb, oy + 112, xa, oy + 112, 'M' + s, in_=0.002, rs=2.14, k=1.44, kb=1.44,
       j=0.3, b=0.573, gr=1, ta=0)
    lab(xa, oy + 112, 'MA_' + s, 'l')
    lab(xb, oy + 112, 'MB_' + s, 'r')
    # averaged PWM stage: output voltage = duty x bus voltage, input current = duty x output current
    y = oy + 288
    text(ox, y - 44, 'PWM stage (averaged): V out = duty x V in, I in = duty x I out', 12)
    lab(ox, y, 'DUTY_E', 'l')
    lab(ox, y + 32, 'VF_' + s, 'l')
    el('VCVS', ox, y, ox + 96, y, 'PV' + s, ic=2, ex='b*clamp(a/5,0,1)+0.01')
    gnd(ox + 96, y + 32)
    res(ox + 96, y, ox + 192, y, 0.01)
    lab(ox + 96, y, 'VX_' + s, 'u')
    lab(ox + 192, y, 'VM_' + s, 'r')
    y += 112
    lab(ox, y, 'DUTY_E', 'l')
    lab(ox, y + 32, 'VX_' + s, 'l')
    lab(ox, y + 64, 'VM_' + s, 'l')
    el('VCCS', ox, y, ox + 96, y, 'PI' + s, ic=3, ex='clamp(a/5,0,1)*(b-c)*100')
    gnd(ox + 96, y)
    lab(ox + 96, y + 32, 'VF_' + s, 'r')
    # bleed resistors keep the motor terminals defined when all four MOSFETs are off
    for x, n in ((ox + 288, 'MA_'), (ox + 400, 'MB_')):
        lab(x, oy + 400, n + s, 'u')
        res(x, oy + 400, x, oy + 496, 10000)
        gnd(x, oy + 496)
    if s == 'L':
        y = oy + 592
        text(ox + 208, y - 28, 'FAULT: click to put a 0.5 Ω short across the left motor', 12, '#c02020')
        lab(ox + 256, y, 'MA_L', 'l')
        el('s', ox + 256, y, ox + 352, y, 'FAULT', p=1)
        res(ox + 352, y, ox + 448, y, 0.5)
        lab(ox + 448, y, 'MB_L', 'r')
    # driver logic
    X = ox + 560
    el('L', X + 64, oy, X, oy, 'DIR_' + s)
    text(X - 16, oy - 20, 'DIR_%s  (H = forward)' % s, 12)
    wire(X + 64, oy, X + 64, oy + 64)
    lab(X + 64, oy, 'DIR_' + s, 'r')
    el('I', X + 64, oy + 64, X + 160, oy + 64)
    lab(X + 160, oy + 64, 'nDIR_' + s, 'r')
    gx = X + 352
    # high side of leg A on for forward, leg B for reverse, only while RUN is high
    for i, (d, h) in enumerate((('DIR_' + s, 'HA_' + s), ('nDIR_' + s, 'HB_' + s))):
        gate('And', gx, oy + 16 + 96 * i, d, 'RUN', h)
    # low side = NOT high side.  With RUN low both high sides are off, so both low sides are on:
    # the motor is shorted and brakes (E-stop, low battery, contactor open or drivers disabled)
    for i, (h, o) in enumerate((('HA_' + s, 'LA_' + s), ('HB_' + s, 'LB_' + s))):
        y = oy + 208 + 80 * i
        lab(gx, y, h, 'l')
        el('I', gx, y, gx + 96, y)
        lab(gx + 96, y, o, 'r')
    text(gx - 32, oy - 20, 'bridge logic', 12)

bridge(1712, 160, 'L', 'LEFT MOTOR CHANNEL  (fuse, H-bridge, hub motor 24 V 100 W)')
bridge(1712, 880, 'R', 'RIGHT MOTOR CHANNEL')

# ---------------------------------------------------------------- output
def xml():
    out = ['<cir f="1" ts="0.0005" ic="8" cb="40" pb="50" vr="30" mts="5e-11">',
           '  <mm nm="pwr" f="0" vt="1.5" be="' + os.environ.get('BETA', '5') + '" la="0" bd="1" sb="0" sbd="0"/>',
           '  <rlm nm="k24" f="0" in="0.2" ron="0.002" rof="1000000000" on="0.12" of="0.04" coR="100" sw="0.005" cs="0" po="1"/>']
    for tag, xy, a in E:
        s = '  <%s x="%d %d %d %d"' % ((tag,) + xy)
        s += ' f="%s"' % a['f']
        for k, v in a.items():
            if k != 'f':
                s += ' %s=%s' % (k, quoteattr(str(v)))
        out.append(s + '/>')
    out.append('  <adj e="%d" ei="0" en="Voltage" mn="19" mx="29.4" st="Battery voltage"/>' % IDX['BT'])
    out.append('</cir>')
    return '\n'.join(out) + '\n'

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    dst = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, 'agv_power_falstad.txt')
    open(dst, 'w').write(xml())
    if '--index' in sys.argv:
        for k, v in IDX.items():
            print(k, v)
    print('wrote %s: %d elements' % (dst, len(E)), file=sys.stderr)
