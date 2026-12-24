# ACC2N_AGV_0.1a — Electrical / Electronics

**Name:** Ojoh Peter Ojochegbe
**Department:** Electrical / Electronics
**Task:** Power circuit: battery, fuse, emergency stop, 12 V, 5 V and 3.3 V rails, and the motor driver. Simulate it powering the motors.
**Report:** [ACC2N_AGV_0.1a_Peter_Electrical.pdf](ACC2N_AGV_0.1a_Peter_Electrical.pdf)  
**Screen recording:** [screen_recording.mp4](screen_recording.mp4) (2 min 53 s: schematic, interactive model, ngspice run and results)

## What I designed

The power circuit of the 6x6 AGV, from the battery terminals to the six hub motors and the three electronics rails.

```
                  F1 40 A
 BATTERY 7S ──────[fuse]──┬── F2 5 A ──┬── buck ── 12 V  camera gimbal, WiFi + LoRa radios
 25.9 V 20 Ah             │            ├── buck ── 5 V ──┬── LIDAR x2, encoders, HX711 x2
 (21 V .. 29.4 V)         │            │                 └── LDO ── 3.3 V  ESP32, IMU
                          │            │
                          │            └── E-STOP (NC) ──┬── precharge relay coil ── ESP32 PRE_EN  ─┐ both gated by
                          │                              └── main contactor coil ── ESP32 MAIN_EN ─┘ battery > 21 V
                          │
                          ├── 10 Ω ── precharge relay ──┐
                          └────────── main contactor ───┴── MOTOR BUS (4700 µF)
                                                              │
                                           6 x [ 10 A fuse ── H-bridge driver ── hub motor ]
```

Schematic, drawn in KiCad 10 ([schematic/agv_power.kicad_sch](schematic/agv_power.kicad_sch), PDF: [schematic/agv_power.pdf](schematic/agv_power.pdf)). KiCad's electrical rules check reports 0 violations.

![Schematic](screenshots/schematic_kicad.png)

Design decisions:

- **The rails are taken before the contactor, the motors after it.** Pressing the E-stop removes motor power but the ESP32, radios and sensors stay alive, so the vehicle can still report telemetry and its fault state.
- **The E-stop is hardware.** The mushroom switch is a normally-closed contact in series with both contactor coils. Pressing it drops the contactor whatever the firmware is doing. The ESP32 can also open the contactor (radio link lost, tilt over 30 degrees), and a comparator opens it when the battery falls below 21 V (it allows it again above 23 V).
- **Dynamic braking.** When the safety loop is dead or the battery is low, the drivers switch on both low-side MOSFETs. The motor is shorted and brakes the wheel, so the vehicle stops instead of coasting.
- **Precharge.** The 4700 µF bus capacitor is charged through 10 Ω for 0.2 s before the main contactor closes, so the contactor never closes onto an empty capacitor.
- **Fuses.** F1 40 A protects the battery and main cable. F2 5 A protects the electronics branch. Each motor channel has its own 10 A fuse, so one failed channel does not stop the other five.

## Component list

References match the schematic.

| Ref | Component | Rating | Qty |
|---|---|---|---|
| BT1 | Battery | 7S Li-ion, 25.9 V nominal (21 V to 29.4 V), 20 Ah | 1 |
| F1 | Main fuse | 40 A | 1 |
| F2 | Electronics fuse | 5 A | 1 |
| F11 to F16 | Motor channel fuses | 10 A | 6 |
| K1 | Precharge relay | 24 V coil | 1 |
| K2 | Main contactor | 24 V coil, 40 A contacts | 1 |
| R1 | Precharge resistor | 10 Ω | 1 |
| C1 | Motor bus capacitor | 4700 µF, 50 V | 1 |
| R2 | Bus bleed resistor | 2.2 kΩ | 1 |
| SW1 | Emergency stop | Mushroom push button, normally closed | 1 |
| D1, D2 | Flyback diodes on the relay coils |  | 2 |
| Q1, Q2 | Low-side MOSFETs switching the relay coils |  | 2 |
| U1 | Buck converter, 12 V rail | 24 V to 12 V, 3 A | 1 |
| U2 | Buck converter, 5 V rail | 24 V to 5 V, 3 A | 1 |
| U3 | Linear regulator, 3.3 V rail | 5 V to 3.3 V, 1 A | 1 |
| U4 | Microcontroller | ESP32 | 1 |
| U5 | Battery under-voltage comparator | Off below 21 V, on above 23 V | 1 |
| U6 | Safety logic | Gates the relay coils, commands the brake | 1 |
| U11 to U16 | Motor drivers | H-bridge, 24 V, 15 A | 6 |
| M1 to M6 | Hub motors | 24 V, 100 W, 6 N·m, 100 RPM | 6 |
| J1 | Rail connectors to the other subsystems | M12; 12 V, 5 V, 3.3 V, ground | 1 |

## Numbers behind the design

| Quantity | Calculation | Result |
|---|---|---|
| Torque per wheel on the 15 degree ramp | 80 kg × 9.81 × (sin 15° + 0.05 cos 15°) × 0.15 m ÷ 6 | 6.0 N·m (the motor's rated torque) |
| Wheel speed at 1.0 / 1.5 m/s | v ÷ (π × 0.3 m) × 60 | 63.7 / 95.5 RPM (under the 100 RPM rating) |
| Motor current at rated load | 100 W ÷ 24 V | 4.17 A |
| Motor constant and resistance | K = 6 N·m ÷ 4.17 A; R = (24 V − K × 10.47 rad/s) ÷ 4.17 A | 1.44 N·m/A, 2.14 Ω |
| Stall current at full battery | 29.4 V ÷ 2.14 Ω | 13.7 A (under the 15 A driver rating) |
| All six motors at rated load | 6 × 4.17 A | 25 A, so F1 = 40 A |
| Electronics load | 12 V × 2.0 A + 5 V × 1.2 A, 90 % efficient converters | about 33 W, 1.3 A from the battery, so F2 = 5 A |
| Battery energy | 25.9 V × 20 Ah | 518 Wh |
| Average power allowed for a 90 minute run | 518 Wh ÷ 1.5 h | 345 W |
| Power climbing at 1 m/s (worst case) | 6 × 18.5 V × 4.17 A + 33 W | about 500 W, 62 minutes if it only climbed |
| Power cruising on the flat | 6 × 11 V × 0.7 A + 33 W | about 80 W, over 6 hours |

A mission with less than about half of its time on the ramp meets the 90 minute target.

Parts these models stand for: 12 V and 5 V rails, a 60 V-input buck regulator IC of 3 to 5 A (TPS5456x or LM2596HV class); 3.3 V rail, a 1 A LDO fed from 5 V (AMS1117-3.3 class), chosen over a third buck because the IMU and ESP32 ADC get a quieter supply and the loss is under 1 W; contactor, 24 V coil with 40 A contacts; motor driver, one 24 V 15 A channel per motor.

## Simulation

Simulated in **ngspice 47**. Figures drawn with Python (matplotlib).

| File | What it is |
|---|---|
| [sim/lib.cir](sim/lib.cir) | Models: fuse, contactor, hub motor, H-bridge driver, buck converter, LDO |
| [sim/agv_power.cir](sim/agv_power.cir) | The power circuit itself |
| [sim/tb_system.cir](sim/tb_system.cir) | Test 1: full mission |
| [sim/tb_fault.cir](sim/tb_fault.cir) | Test 2: faults |
| [sim/tb_rails.cir](sim/tb_rails.cir) | Test 3: the three rails |
| [sim/tb_driver.cir](sim/tb_driver.cir) | Test 4: one motor driver channel |

Run everything with `sim/run_all.sh` (needs `ngspice`, `python3`, `numpy`, `matplotlib`). Add `--show` to open the figures in windows.

### Test 1: power-up, drive, climb, spin turn, emergency stop

![Test 1](screenshots/sim1_full_mission.png)

- Rails are up 5 ms after the battery is connected, and do not move for the rest of the run.
- Precharge: inrush is limited to 3.9 A and the bus reaches 95 % in 0.15 s.
- On the 15 degree ramp each motor draws 4.3 A and the battery supplies 22 A at 24.7 V. The wheels turn at 65 RPM (1.0 m/s).
- Spin turn: the left side runs forward and the right side in reverse (up to +35 / −32 RPM).
- E-stop at 4.2 s: the safety loop goes to 0 V, battery current falls to the 1.3 A electronics load at once, and the wheels stop in 0.6 s. The rails stay at 12 V, 5 V and 3.3 V.

### Test 2: shorted motor, then low battery

![Test 2](screenshots/sim2_faults.png)

- A short across motor 3 pulls the battery current to 39.5 A. The motor 3 fuse opens in about 5 ms. The 40 A main fuse does not open and the other five motors keep running.
- The battery is then run down. At 21.0 V the contactor opens, the drivers brake, and the wheels stop in 0.6 s. The rails still regulate at 20 V.

### Test 3: the rails from full battery to empty

![Test 3](screenshots/sim3_rails.png)

Switching models of the converters, with load steps on each rail and the battery falling from 29.4 V to 21 V. Worst deviation: 12 V rail −0.5 %, 5 V rail −0.8 %, 3.3 V rail −0.1 %.

### Test 4: motor driver close up

![Test 4](screenshots/sim4_motor_driver.png)

One H-bridge channel switching at 20 kHz with the motor loaded to the ramp torque: 4.3 A average with 0.15 A of ripple.

## Interactive model

A reduced version of the circuit (one motor per side) runs live in the browser in Falstad CircuitJS: the E-stop, contactor inputs, direction inputs, speed slider, battery-voltage slider and a motor fault switch can all be operated while it runs. Instructions, the link and the differences from the full design are in [falstad/README.md](falstad/README.md).

![Interactive model](screenshots/falstad_interactive.png)

## Limits of the model

- **Brushed DC motor model.** The simulator has no brushless hub motor, so each motor is a 24 V DC motor model with the same voltage, power, torque and speed, driven by an H-bridge. The real brushless motor needs a three-phase bridge of the same rating.
- **Averaged converters in the long tests.** Tests 1 and 2 use averaged models of the H-bridges and buck converters so that five seconds can be simulated. The switching behaviour is shown separately in Tests 3 and 4.
- **Fuses are faster than real ones.** The fuse model uses a 50 ms thermal time constant so that a fault fits in a short run. A real fuse takes longer. In the real circuit the driver's own over-current limit acts first and the fuse is the backup.
- **Wheels are independent.** Each wheel carries one sixth of the vehicle and is not coupled to the others through the ground, which is why wheel 3 stops alone in Test 2.
- **Open-loop speed.** The PWM duty is set by hand in the testbench. Speed control with encoder feedback is the Mechatronics task.
- **Holding on the ramp.** Dynamic braking slows the vehicle but cannot hold it still on a slope. A parking brake would be needed for that.

## Software used

KiCad 10 (schematic; the file is generated by [schematic/gen_schematic.py](schematic/gen_schematic.py)), ngspice 47, Python 3 with numpy and matplotlib, Falstad CircuitJS 5.0.6 (interactive model). Screen recording: SimpleScreenRecorder.
