# Fixed-point FIR signed arithmetic, rounding, and saturation

[日本語](README.ja.md)

This is a teaching material that cross-checks numerical operations and handshakes using a 2-tap multiply-accumulate (MAC) unit. Inputs, coefficients, and outputs are signed 8-bit values. Set the number of fractional bits, FRAC, to 3 or 4. Expected values are computed using Python's arbitrary-precision integers.

## Rounding and saturation from a wide MAC result

Form a wide integer MAC from the input and coefficients at acceptance, round it, and then saturate it to the 8-bit range.

```mermaid
flowchart LR
  accTitle: Rounding and saturation from a wide MAC result
  accDescr: Form a wide integer MAC from the input and coefficients at acceptance, round it, and then saturate it to the 8-bit range.
  I["Accepted sample and coefficients"] --> A["2-tap MAC of the current value and the previous value"]
  A --> R["Rounding for the FRAC portion"] --> S["Saturation to -128 to 127"] --> O["Hold result and clipped values"]
  H["History updated only upon acceptance"] --> A
```

The figure shows the order of numerical processing. Each box does not represent an independent pipeline stage.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| Rounding midpoint | Round away from zero | Boundaries for positive and negative values |
| Upper and lower limits and saturation | Check the full-width result before narrowing it | result and clipped |
| Waiting for output | Hold the result and limit new acceptance | READY, VALID, and hold |

## Numerical and cycle specifications

Define calculations using integer representation values (raw values) as follows.

```text
A = signed(sample) × signed(c0) + signed(previous_sample) × signed(c1)
R = round(A / 2^FRAC)       Round to nearest, ties away from zero
result = clamp(R, -128, 127)
clipped = (result != R)
```

Update the previous sample **Only when an input is accepted**, and capture the current input and coefficient upon acceptance. The reset returns the history to zero. Python rounds from the quotient and remainder of the absolute value, whereas RTL forms the dot product with wide integers and then rounds and saturates, so it does not reduce to 8 bits before comparison.

Processing is performed one item at a time. The result register is enabled `LATENCY` clock cycles later, and the time from input acceptance to the first output handshake-possible edge is LATENCY+1 clock cycles. Waiting for output READY holds the value and clipped state. It is not an FIR pipeline that accepts new inputs every clock cycle.

The configurations are `q3-latency1` and `q4-latency3`. It is not the Cartesian product of all parameters.

## Inspection and execution

Fixed stimuli include zero, positive and negative, exact upper and lower limits, rounding of midpoints, rounding boundaries, positive and negative saturation, history terms, output wait, and reset during processing. Random tests vary inputs and coefficients across their full 8-bit ranges and vary the output stall duration. Continue issuing other input VALID during processing and output wait, and confirm that they are not accepted. Cross-check READY/VALID per clock, valid results, clipped values, output hold, and counts of accepted, completed, and saturated items.

[Requirements catalog](requirements.json) has 2 requests and 10 targets. Detects four types of mutations: sign errors, rounding omissions, saturation omissions, and output LSB inversion. `OBS` is a diff-verification log that outputs only valid observations, and it is also used with [Multiple simulator examples](../local-differential/README.md).

```sh
python3 examples/local-dsp/run.py
python3 examples/local-dsp/run.py --profile nightly
python3 -m unittest discover -s examples/local-dsp/tests -v
```

Use [Shared procedure](../local-common/README.md). smoke is 64 operations × 1 seed, nightly is 500 × 3 seeds. Tests for fixed operations and processing interruptions are separate. checks are in clock counts, JUnit has 14/18 items.

Frequency characteristics due to coefficient quantization, floating-point, FFT, signal quality, and arithmetic unit synthesis efficiency/timing are out of scope. It is a teaching material that specifies integer operations, rounding methods, and saturation ranges first, and aligns the representations of values to be compared.
