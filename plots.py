"""Creates transient.png (ngspice) and bode.png (averaged model) for the closed loop.

Needs: numpy, matplotlib, ngspice.
"""
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

net = open("buck_kapali_cevrim.cir").read().replace(
    "\n.end", "\n.control\nrun\nlinearize v(out) i(l1)\nwrdata tran.txt v(out) i(l1)\n.endc\n.end")
open("plot_tmp.cir", "w").write(net)
subprocess.run(["ngspice", "-b", "plot_tmp.cir"], check=True, capture_output=True)
d = np.loadtxt("tran.txt")
t, v, i = d[:, 0] * 1e3, d[:, 1], d[:, 3]

fig, ax = plt.subplots(3, 1, figsize=(9, 8))
ax[0].plot(t, v); ax[0].set_title("Soft start and load step (ngspice)"); ax[0].set_ylabel("Vout (V)")
ax[1].plot(t, i, lw=0.5); ax[1].set_ylabel("Inductor current (A)")
m = (t > 5.8) & (t < 8.8)
ax[2].plot(t[m], v[m]); ax[2].set_ylim(4.85, 5.15)
ax[2].set_title("Zoom: 0.5 A to 1 A at 6 ms, back at 8 ms"); ax[2].set_ylabel("Vout (V)")
for a in ax:
    a.set_xlabel("time (ms)"); a.grid(alpha=0.3)
fig.tight_layout(); fig.savefig("transient.png", dpi=120)

# Loop gain of the averaged model (same values as the netlist)
f = np.logspace(2, 5, 3000); s = 2j * np.pi * f
par = lambda a, b: a * b / (a + b)
zi = par(10e3, 499 + 1 / (s * 10e-9))
zf = par(10e3 + 1 / (s * 12e-9), 1 / (s * 330e-12))
a_ea = 1e5 / (1 + s * 100e6 * 16e-12)
comp = (zf / zi) / (1 + (1 + zf * (1 / zi + 1 / 10e3)) / a_ea)
zo = par(0.05 + 1 / (s * 100e-6), 10)
plant = zo / (zo + 0.1 + s * 100e-6) * 12 / 2      # Vin / ramp amplitude
loop = plant * comp
mag = 20 * np.log10(np.abs(loop)); ph = np.degrees(np.unwrap(np.angle(loop)))
k = np.argmax(mag < 0); pm = 180 + ph[k]

fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
ax[0].semilogx(f, mag); ax[0].axhline(0, color="k", lw=0.8); ax[0].set_ylabel("Loop gain (dB)")
ax[0].set_title(f"Averaged model: crossover {f[k]/1e3:.1f} kHz, phase margin {pm:.0f} deg (10 ohm load)")
ax[1].semilogx(f, ph); ax[1].set_ylabel("Phase (deg)"); ax[1].set_xlabel("frequency (Hz)")
for a in ax:
    a.axvline(f[k], color="r", ls="--", lw=0.8); a.grid(which="both", alpha=0.3)
fig.tight_layout(); fig.savefig("bode.png", dpi=120)
print(f"crossover {f[k]:.0f} Hz, PM {pm:.1f}")
