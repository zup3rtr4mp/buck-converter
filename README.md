# 12 V to 5 V Buck Converter (simulation)

100 kHz, 1 A buck converter with voltage-mode control and a Type III compensator.
Simulated in LTspice and ngspice. No PCB or hardware measurements yet.

## Files
- `buck_acik_cevrim.cir`: open loop (fixed duty cycle)
- `buck_kapali_cevrim.cir`: closed loop with soft start and load step

## Block diagram
```mermaid
flowchart LR
  VIN[12 V] --> SW[switch + diode] --> LC[L-C filter] --> OUT[5 V load]
  OUT --> DIV[divider] --> EA[error amp + Type III]
  REF[2.5 V soft-start reference] --> EA
  EA --> PWM[PWM comparator]
  RAMP[100 kHz ramp] --> PWM
  PWM --> SW
```

## Simulation
![transient](transient.png)
![bode](bode.png)

`plots.py` regenerates both figures. The Bode plot comes from an averaged model, not from the switching circuit.

## Design
- L = 100 uH, C = 100 uF (50 mOhm ESR)
- LC resonance about 1.6 kHz, ESR zero about 32 kHz
- Target crossover 10 kHz (fsw / 10)
- Averaged-model estimate: crossover about 10 kHz, phase margin about 65 degrees
- Ideal switch and behavioural error amplifier / PWM ramp

## Results (LTspice, 12 V input)
| Quantity | Value |
|---|---|
| Output voltage | 5.00 V |
| Output ripple (0.5 A) | 15 mV |
| Load step 0.5 A to 1 A, dip | 67 mV |
| Load step 1 A to 0.5 A, overshoot | 71 mV |
