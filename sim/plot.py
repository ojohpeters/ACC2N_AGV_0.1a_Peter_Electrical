#!/usr/bin/env python3
"""Turn the ngspice result tables in out/ into PNG figures in ../screenshots/.
Add --show to also open the figures in windows (for the screen recording)."""
import os, sys
import numpy as np
import matplotlib
SHOW = "--show" in sys.argv
if not SHOW:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
PNG = os.path.join(HERE, "..", "screenshots")
os.makedirs(PNG, exist_ok=True)


def load(name):
    path = os.path.join(OUT, name + ".txt")
    if not os.path.exists(path):
        return None
    with open(path) as f:
        cols = f.readline().split()
    data = np.loadtxt(path, skiprows=1)
    return {c: data[:, i] for i, c in enumerate(cols)}


def finish(fig, axes, name, title):
    for ax in axes:
        ax.grid(alpha=0.3)
        if ax.get_legend_handles_labels()[0]:
            ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), frameon=False, fontsize=9)
    fig.suptitle(title, fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(PNG, name + ".png"), dpi=130)
    if not SHOW:
        plt.close(fig)
    print("wrote", name + ".png")


def mark(axes, events):
    for t, label in events:
        for ax in axes:
            ax.axvline(t, color="0.55", lw=0.8, ls="--")
        axes[0].text(t, 1.02, label, transform=axes[0].get_xaxis_transform(),
                     rotation=30, fontsize=8, ha="left", va="bottom")


def system():
    d = load("system")
    if d is None:
        return
    t = d["time"]
    fig, ax = plt.subplots(5, 1, figsize=(12, 11.5), sharex=True)
    ax[0].plot(t, d["v(batt)"], label="battery")
    ax[0].plot(t, d["v(vbus)"], label="motor bus")
    ax[0].plot(t, d["v(safe)"], label="E-stop loop", lw=1)
    ax[0].set_ylabel("V")
    ax[1].plot(t, d["v(v12)"], label="12 V rail")
    ax[1].plot(t, d["v(v5)"], label="5 V rail")
    ax[1].plot(t, d["v(v33)"], label="3.3 V rail")
    ax[1].set_ylabel("V")
    ax[2].plot(t, d["v(ibat)"], label="battery current")
    ax[2].plot(t, d["v(im1f)"], label="motor 1 (left)")
    ax[2].plot(t, d["v(im4f)"], label="motor 4 (right)")
    ax[2].set_ylabel("A")
    ax[3].plot(t, d["v(rpm1)"], label="wheel 1 (left)")
    ax[3].plot(t, d["v(rpm4)"], label="wheel 4 (right)")
    ax[3].axhline(63.7, color="0.6", lw=0.8, ls=":")
    ax[3].set_ylabel("RPM")
    ax[4].plot(t, d["v(duty_l)"], label="PWM duty (left)")
    ax[4].plot(t, d["v(tl)"] / 5.07, label="slope load (1 = 15 deg)")
    ax[4].plot(t, d["v(estop)"], label="E-stop released")
    ax[4].set_ylabel("0..1")
    ax[4].set_xlabel("time (s)")
    mark(ax, [(0.1, "precharge"), (0.3, "main contactor"), (0.5, "drive"), (1.5, "15 deg ramp"),
              (2.5, "flat"), (2.95, "spin turn"), (3.7, "forward"), (4.2, "E-STOP")])
    finish(fig, ax, "sim1_full_mission", "Test 1 - power-up, drive, climb, spin turn, emergency stop")


def fault():
    d = load("fault")
    if d is None:
        return
    t = d["time"]
    fig, ax = plt.subplots(4, 1, figsize=(12, 9.5), sharex=True)
    ax[0].plot(t, d["v(batt)"], label="battery")
    ax[0].plot(t, d["v(vbus)"], label="motor bus")
    ax[0].axhline(21, color="r", lw=0.8, ls=":")
    ax[0].set_ylabel("V")
    ax[1].plot(t, d["v(v12)"], label="12 V rail")
    ax[1].plot(t, d["v(v5)"], label="5 V rail")
    ax[1].plot(t, d["v(v33)"], label="3.3 V rail")
    ax[1].set_ylabel("V")
    ax[2].plot(t, d["v(ibat)"], label="battery current")
    ax[2].plot(t, d["v(im1f)"], label="motor 1 (healthy)")
    ax[2].plot(t, d["v(im3f)"], label="motor 3 (shorted)")
    ax[2].set_ylabel("A")
    ax[3].plot(t, d["v(rpm1)"], label="wheel 1")
    ax[3].plot(t, d["v(rpm3)"], label="wheel 3")
    ax[3].set_ylabel("RPM")
    ax[3].set_xlabel("time (s)")
    mark(ax, [(1.5, "motor 3 short, F13 blows"), (2.0, "battery running down"), (3.22, "under-voltage cut-off")])
    finish(fig, ax, "sim2_faults", "Test 2 - motor short blows one fuse; low battery opens the contactor")


def rails():
    d = load("rails")
    if d is None:
        return
    t = d["time"] * 1e3
    fig, ax = plt.subplots(4, 1, figsize=(12, 9.5), sharex=True)
    ax[0].plot(t, d["v(vin)"], label="battery")
    ax[0].set_ylabel("V")
    for a, key, nom in ((ax[1], "v(v12)", 12), (ax[2], "v(v5)", 5), (ax[3], "v(v33)", 3.3)):
        a.plot(t, d[key], label=f"{nom} V rail")
        a.axhline(nom * 1.05, color="r", lw=0.8, ls=":")
        a.axhline(nom * 0.95, color="r", lw=0.8, ls=":")
        a.set_ylim(nom * 0.85, nom * 1.1)
        a.set_ylabel("V")
    ax[3].set_xlabel("time (ms)")
    mark(ax, [(8, "12 V load 1->3 A"), (10, "5 V load 0.5->1.5 A"), (12, "3.3 V load 0.1->0.5 A"),
              (20, "battery 29.4->21 V")])
    finish(fig, ax, "sim3_rails", "Test 3 - rails (switching model): load steps and battery full to empty, +/-5 % limits dotted")


def driver():
    d = load("driver")
    if d is None:
        return
    t = d["time"] * 1e3
    fig, ax = plt.subplots(3, 1, figsize=(12, 8))
    ax[0].plot(t, d["v(im)"], label="motor current (A)")
    ax[0].plot(t, d["v(w)"] * 9.5493 / 10, label="speed (RPM / 10)")
    ax[0].set_xlabel("time (ms)")
    z = (t > 55) & (t < 55.2)
    ax[1].plot(t[z], d["v(a)"][z] - d["v(b)"][z], label="H-bridge output A-B (V)")
    ax[1].plot(t[z], d["v(tri)"][z] * 25.9, label="carrier (scaled)", lw=0.8)
    ax[1].plot(t[z], d["v(duty)"][z] * 25.9, label="duty 0.6 (scaled)", lw=0.8)
    ax[2].plot(t[z], d["v(im)"][z], label="motor current ripple (A)")
    ax[2].set_xlabel("time (ms) - zoom on 4 PWM periods")
    finish(fig, ax, "sim4_motor_driver", "Test 4 - one driver channel: 20 kHz PWM, motor under 15 deg slope load")


if __name__ == "__main__":
    for f in (system, fault, rails, driver):
        f()
    if SHOW:
        plt.show()
