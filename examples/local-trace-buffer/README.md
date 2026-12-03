# Using an on-chip trace buffer to turn a hardware failure into a fixed regression

[日本語](README.ja.md)

On silicon or prototypes, you cannot observe waveforms inside the circuit. This example captures circuit inputs every clock in an on-chip trace buffer, converts a captured trace into simulation input, and keeps it as a reproducible regression case.

1. In the simulated field unit, the monitored frame-length checker flags valid traffic as an error. The trace buffer records inputs before and after triggering on that error.
2. Read out the records. The content of the record is [`field/issue-0001.trace`](field/issue-0001.trace).
3. [`replay.py`](replay.py) converts the record into a sequence of inputs starting from a known state.
4. Running the older version of the circuit with that sequence reproduces the error, while the fixed version does not. Include this in every regression run.

No execution is performed on the actual hardware or FPGA. "Actual hardware" refers to the simulation of an older version of the circuit and the trace buffer. The differences between simulation and evaluation of prototypes and actual chips are summarized in [Prototyping and post-silicon validation](../../docs/method/prototyping-and-post-silicon.md).

## Specification

### Trace buffer (`rtl/trace_buffer.sv`)

| Input / State | Behavior |
| --- | --- |
| `arm` (one-clock pulse) | Capture the `post`, trigger selection, value, and mask, and begin capturing from the next clock cycle. `arm` during capture restarts the capture |
| Capturing | Write `sample` (9 bits) to the ring every clock. `kept` is the number written, stop at `DEPTH`. |
| Trigger | `trig_sel=0` is `(sample & mask) == (value & mask)`, `trig_sel=1` is an external signal (here, an error in the monitored circuit). Trigger only on the first match during capture. Do not retrigger during `post`. |
| After trigger | Write `post` (0 to `DEPTH-1`) and stop (`done`). The window contains the last `min(writes, DEPTH)` entries; if the trigger fires early, the preceding portion is shorter. |
| Read | During `done`, for each `rd_req`, return the next sample in the window on the following clock. In order from oldest, attach `rd_trig` to the trigger sample and `rd_last` to the last sample. Ignore requests after the last one and requests before `done`. |
| Reset | Reset everything to initial values. The window also becomes unreadable. |

The configuration consists of two sets: `DEPTH=16` (`d16`) and `DEPTH=8` (`d8`).

### The monitored circuit (`rtl/frame_monitor.sv`)

Bytes between `0x7e` flags form one frame. If the frame exceeds `MAXLEN` (4) bytes, assert `error` for one cycle on the clock after the byte that crosses the limit. Two consecutive flags and a frame of exactly 4 bytes are both valid communications.

`MUTATION=1` is an older version that was mounted on the actual hardware. Because the flag immediately following a flag is counted as data, a frame of exactly 4 bytes following two consecutive flags is incorrectly reported as too long. This is a sequence that rarely occurs in valid communications.

The testbench connects the input `{valid, data}` of the monitored circuit to the `sample` of the trace buffer, and `error` to an external trigger.

## Takeaway flow

The `field-old-revision` simulation stands in for the field hardware in this example. A valid communication of approximately 200 clocks is fed into the older version of the circuit. Among them, there is one instance of two consecutive flags and a 4-byte frame. The trace buffer is captured by `post=3` and an external trigger, and read out after stopping. The content read from `d16` matches the saved dump (the self-test performs cross-checking).

The dump contains one sample per line: a number, `valid`, `data`, and a trigger mark.

```text
05 1 7e 0
06 1 7e 0
07 1 10 0
08 0 99 0
09 1 20 0
0a 1 30 0
0b 1 40 0
0c 1 7e 1
```

`replay.py` converts the dump into an input sequence according to the following rules.

- At the beginning of the **Start from a known state.** window, the state within the circuit (frame length) is unknown. Immediately after the flag following the data, the length is 0 in all versions, so playback starts from that first point within the window. Reset before replay.
- **A known state is required before the trigger.** The error visible in the trigger sample originates in an earlier byte, so the known state must precede the trigger. Windows that are too short are rejected.
- **Corrupted dumps are rejected.** Check the record order, value ranges, presence of exactly one trigger marker, and that the dump fits the buffer depth.

In the `d8` window, only four samples remain before the trigger, and none of them contain a flag. `replay.py` rejects this window (self-test). The number of samples to retain before the trigger (`DEPTH-1-post`) is a design decision that determines whether it can be replayed.

The replay sequence corresponds to the `replay-field-issue-0001` case. The expected results come from a model of the specified behavior. The fixed version passes, while replay of the older version (`detect-mutation1-by-replay`) reports `TR_DUT` at the trigger position.

## Independent expected results

`model.py` is the model with the specification rewritten.

- The trace buffer holds a list of all samples after `arm` and uses the last `min(writes, DEPTH)` samples as the window when stopped. It has neither a ring buffer nor pointers. Across 400 random cases, the self-test compares the windows with a third implementation that uses pointers.
- The monitored circuit is a model that simply counts the number of bytes from the flag. Older versions also use the same model switching.

The testbench provides inputs for each line and compares the output before the edge with bit-exact matching.

| Items to compare | Failure label |
| --- | --- |
| The output must not be unknown. | `TR_X` |
| The circuit to monitor `error` | `TR_DUT` |
| `busy` and `done` | `TR_STATUS` |
| `kept` | `TR_COUNT` |
| `rd_valid`, `rd_last`, and the read value | `TR_READ` |
| `rd_trig` | `TR_MARK` |

## Stimulus

- **`capture`**: A fixed scenario that reaches all targets. The cases exercise reading before any capture, a matching trigger after the ring wraps (repeat the value during `post` to check it does not retrigger), reading past the last entry, an early masked trigger with `post=0`, `post=DEPTH-1`, rearming capture, reset during capture, an external trigger from the monitored circuit's error signal, and `arm` after completion.
- **`field-fixed-revision`**: Stream the same communication as the "actual device" through the fixed version. No error occurs, so the trigger does not fire, capture continues, and reads are ignored.
- **`replay-field-issue-0001`**: A sequence of replays created from a saved dump.
- **`random-seed*`**: Using the seed, mix captures triggered by a value match or an external signal with resets, communication-only intervals, and input concurrent with `arm`. Smoke has 6 operations; nightly has 20 operations × 3 seeds.

## Requirements and goals

5 requirements and 18 targets (`requirements.json`).

| Requirement | Goals |
| --- | --- |
| `TR-CAPTURE` | One ring traversal, early trigger, `post=0`, `post=DEPTH-1` |
| `TR-TRIGGER` | Match, match with mask, external signal |
| `TR-READ` | Trigger mark, last mark, request after the last, request before stopping |
| `TR-CONTROL` | `arm` from idle, `arm` after completion, restarting capture, and reset during capture |
| `TR-FIELD` | Two consecutive flags, exactly 4-byte frames, error for frames that are too long |

## Deliberate implementation faults

| Mutation | Description | Cases to detect | scheduled label |
| --- | --- | --- | --- |
| 1 | Old version of the monitored circuit (hardware bug) | `detect-mutation1-by-replay` | `TR_DUT` |
| 2 | Write one more than `post` | `detect-mutation2` | `TR_STATUS` |
| 3 | Set the window head to 'one lap ago' regardless of the number written | `detect-mutation3` | `TR_READ` |
| 4 | `kept` does not stop at `DEPTH` | `detect-mutation4` | `TR_COUNT` |
| 5 | Retrigger on a match during `post` | `detect-mutation5` | `TR_STATUS` |
| 6 | Compare all bits, ignoring the mask | `detect-mutation6` | `TR_STATUS` |
| 7 | Place the trigger marker one sample too late | `detect-mutation7` | `TR_MARK` |

Mutations 2–7 are `capture`, mutation 1 is in the replay sequence, and both configurations detect them with the expected labels. `field-old-revision` is a diagnostic that installs the old revision and checks that trace capture and readout still work as expected.

## Run the example

```sh
python3 examples/local-trace-buffer/run.py --out artifacts/local-trace-buffer-smoke
python3 examples/local-trace-buffer/run.py --profile nightly --out artifacts/local-trace-buffer-nightly
python3 examples/local-trace-buffer/replay.py examples/local-trace-buffer/field/issue-0001.trace
python3 -m unittest discover -s examples/local-trace-buffer/tests
```

The only required tool is Icarus Verilog. `replay.py` emits one clock cycle per line (`valid data`). On rejection it prints the reason and exits with status 1. `--demo-bug 1` to `7` introduce mutations into normal cases and verify that the exit code becomes 1.

The output is in the format of [Shared runner](../local-common/README.md). JUnit reports 26 smoke cases and 30 nightly cases across two configurations. Each configuration contributes three directed cases, one random case for smoke or three for nightly, one diagnostic, seven mutation detections, and one coverage-goal check.

There are 11 self-tests. The checks compare capture windows with a third, pointer-based implementation and exercise both versions of the monitored circuit. Both must accept valid traffic without reporting an error. A saved dump must match the old version's readout, and replay must reproduce its error at the same position while the fixed version stays error-free. Other checks cover rejection of an undersized window and six malformed dumps, command output and rejection behavior, counts, all configurations and their evidence, `--demo-bug`, and seed reproducibility. If Icarus is not found, fail without skipping.

## Verification scope and limitations

- The sample has only 9 bits of input to the monitored circuit, with no timestamps. Since recording occurs every clock cycle, the time sequence within the window can be played back as-is. It does not handle methods that stop the clock to record or compressed recordings.
- Reading is performed via `rd_req` from the testbench. It does not have paths to extract data externally on actual hardware, such as JTAG or UART.
- Trace replay is possible only if it can start at a point where the circuit state is known. The circuit in this example has a small state, and the point of establishing a known state (the flag after the data) is clear. In circuits with large state, it is necessary to extract the state itself, for example by reading out scan chains.
- This assumes that the recorded data is the actual input to the hardware. On the actual hardware, the recorded data and the actual inputs may shift relative to each other at clock switching or capture times.
- We have verified only two sets of `DEPTH` and `post` windows.

## Verification record

On 2026-11-21, smoke (seeds 17, 3, and 100) and nightly (`--timeout 60`) passed with Python 3.13 and an Icarus Verilog 14.0 development build. Both configurations reached all 18 goals. All 11 self-tests also passed. Verilator 5.052 reported zero warnings with `--lint-only --Wall` for trace-buffer mutations 0 and 2–7 at `DEPTH=8` and for monitored-circuit mutations 0 and 1.

We added ten unplanned faults to a working copy of the RTL and ran smoke. Eight caused the test to fail.

| Fault | First failing check |
| --- | --- |
| Place the last mark one position earlier | `TR_READ` |
| Do not erase `kept` with `arm` | `TR_COUNT` |
| Remember the trigger position one position later | `TR_MARK` |
| Do not write samples between `post` | `TR_READ` |
| Read the sample one position ahead | `TR_READ` |
| When `post=0`, reduce the number of reads by one | `TR_READ` |
| Do not look at the `valid` bit in the match comparison | `TR_STATUS` |
| The counter for the monitored circuit does not stop at 7 but wraps around | `TR_DUT` |
| Also accepts read requests when `done` is not set | Remains passing. Before `done`, the number of reads is always 0, so there is no difference in behavior |
| The monitored circuit can also output an error via a flag | Remains passing. In the fixed version, the flag always enters a branch that does not pass the error determination, so there is no difference in behavior |
