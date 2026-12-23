# Interactive model (Falstad CircuitJS)

A version of the power circuit that can be operated live in the browser: click the E-stop, switch the contactor, move the speed slider, reverse a motor, blow a fuse.

![Interactive model](../screenshots/falstad_interactive.png)

## Open it

- Open the link in [link.txt](link.txt) (it holds the whole circuit), or
- go to <https://www.falstad.com/circuit/circuitjs.html>, then **File → Open File...** and choose [agv_power_falstad.txt](agv_power_falstad.txt).

## Operate it

| Do this | What happens |
|---|---|
| Click `PRE_EN`, `MAIN_EN`, `DRV_EN` to **H** | K1 closes and charges the bus through 10 Ω. When the bus reaches 95 % of battery voltage K2 closes. 10 ms later the drivers are enabled. |
| Click `DIR_L` and `DIR_R` to **H**, move **Speed (PWM duty)** | Both motors run forward. At 60 % duty: 15.3 V at the motor, 2.7 A, 64 RPM. At full duty: 4.3 A, 103 RPM, 10.5 A from the battery. |
| Set `DIR_R` to **L** | Spin turn: the right motor reverses. Reversing at full speed draws up to 18 A for a moment. |
| Click **E-STOP** | The safety loop goes to 0 V, K1 and K2 open, both low-side switches close and the motors brake to a stop in about 0.6 s. The 12 V, 5 V and 3.3 V rails stay on. Click again to release. |
| Move **Battery voltage** below 21 V | The under-voltage comparator opens the contactor and brakes the motors. It allows them again above 23 V. |
| Click the **FAULT** switch | A 0.5 Ω short across the left motor draws 43 A. The left 10 A fuse opens in about 0.2 s. The 40 A main fuse holds and the right motor keeps running. Press **Reset** (top right) to restore the fuse. |

To plot a value, right-click a part and choose **View in New Scope**.

## How it differs from the full design

The schematic in `schematic/` and the ngspice files in `sim/` are the design. This model is reduced so that it runs in real time in a browser:

- **Two motors, not six.** One channel per side.
- **Averaged PWM.** The PWM stage is a block that sets motor voltage = duty × bus voltage and input current = duty × motor current. The 20 kHz switching waveforms are in ngspice Test 4.
- **Ideal switches for the bridge MOSFETs** (20 mΩ when on), and ideal blocks for the buck converters and regulator.
- **Motor load.** The simulator's motor has friction but no load-torque input. The friction is set so each motor draws its rated 4.17 A at 24 V and 100 RPM. The ramp load is in ngspice Test 1.
- **Sequencing in hardware.** In the full design the ESP32 firmware times the precharge and enables the drivers. Here a comparator (bus above 95 % of battery), a 10 ms delay and a soft-start ramp do that job, so the circuit behaves correctly whatever order the inputs are clicked in.
- **Braking.** Each bridge leg is complementary, so the motors are braked whenever the drivers are not running, not only on E-stop and low battery.
- **Logic supply.** The logic gates are ideal and are not powered from the 5 V rail.

## Checks run

The circuit was run in the simulator's own engine (CircuitJS 5.0.6, the version on falstad.com) with scripted inputs: power-up and drive, spin turn, E-stop, motor fault, battery run-down and recovery, and a sequence of inputs clicked in a deliberately bad order. All completed without a solver error, and the numbers in the table above are from those runs.

`gen_falstad.py` generates `agv_power_falstad.txt`.
