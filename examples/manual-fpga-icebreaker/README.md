# Implementing and verifying a self-checking ALU on an iCEBreaker FPGA

[日本語](README.ja.md)

This FPGA exercise takes a design from RTL functional verification through device-specific synthesis, place and route, bitstream generation, and a verdict on the physical board. Dedicated CI automates the stages that do not require hardware. Read this exercise alongside [FPGA verification workflow](../../docs/method/fpga-verification.md).

It reuses the existing [Synthesizable self-checking testbench](../local-synth-testbench/README.md). An LFSR generates 64 stimuli. A MISR compresses the ALU responses into a signature. The board top connects the reset button and LEDs. This minimal design illustrates both verification of an FPGA product and FPGA prototyping for an ASIC.

**Scope checked in the initial revision (2026-12-03)**. The initial review checked the public board documentation, pin numbers, and the existing RTL interfaces. The calculated correct signature was 0xdca2, and the signature before including the final response was 0xe65c. At that point, the new RTL and testbench simulation, synthesis, place and route, bitstream generation, board programming, and hardware operation had not been run. The values below are expectations. For actual verdicts and measurements after automation was added, see the [FPGA verification workflow history](https://github.com/kurochan001/lsi-verification-handbook/actions/workflows/fpga.yml). The physical board has not been tested.

## Automated run without FPGA hardware

The exercise reuses the [Pinned OSS CAD Suite](../../tools/ENVIRONMENT.md#pinned-oss-cad-suite) release dated 2026-10-31. GitHub Actions runs the [Dedicated workflow](../../.github/workflows/fpga.yml) on pushes to main, pull requests, a schedule at 03:43 Japan Standard Time each day, and manual dispatch. The workflow leaves physical board programming to the manual exercise.

```sh
python3.13 tools/setup_oss_cad.py --out artifacts/toolchains/oss
python3.13 tools/run_fpga.py --oss-home artifacts/toolchains/oss/oss-cad-suite \
  --out artifacts/fpga-auto
```

If the pinned tools are already installed, omit the first line. Choose a new output directory for every run.

| Automated check | Configurations and pass criteria |
| --- | --- |
| RTL and post-mapping functional simulation | For the correct design and mutant 7, check the expected green/red indication, reset, restart, and retention of the completed result |
| Fault detection | Check that applying the correct-design expectation to mutant 7 produces the intended LED mismatch and a nonzero exit for both RTL and post-mapping simulation |
| FPGA synthesis | Synthesis and structural checks pass for both configurations and produce netlists |
| Place and route | Two configurations, each with seeds 1 and 17. Use the JSON report to check the 12 MHz CLK constraint, achieved frequency, logic cell use, and device resource limits nextpnr keeps the constraint as a whole number of picoseconds and reports 12 MHz as 83,333 ps (12.00004768 MHz), so the constraint is compared as a period, within 1 ps. |
| Bitstream | icepack succeeds for all four configurations and produces nonempty files. Record their SHA-256 hashes |
| Evidence | Check the pinned tool versions and file contents before and after execution, input hashes, all 26 planned and completed checks, JSON, and JUnit |

Failures, timeouts, and missing results fail the automated check. GitHub Actions retains logs, synthesis and place-and-route reports, netlists, the four bitstreams when generated, summary.json, manifest.json, and junit.xml as artifacts for 14 days. A passing CI run leaves physical board measurements and complete physical timing sign-off to be performed separately.

## Target and files

| Item | Description |
| --- | --- |
| Board | iCEBreaker main board (iCE40UP5K, SG48 package, 12 MHz). Bitsy and other boards use different hardware configurations |
| [icebreaker_selftest.sv](icebreaker_selftest.sv) | Synchronizes reset release in two stages, starts the ALU self-test once, and displays the result on the LEDs |
| [board_tb.sv](board_tb.sv) | Automated check observing only the four board pins. Used for both RTL and the FPGA functional netlist |
| [icebreaker.pcf](icebreaker.pcf) | Pin assignments and a 12 MHz clock constraint |
| Existing RTL | [ALU](../local-synth-testbench/rtl/alu_unit.sv) and [Self-test circuit](../local-synth-testbench/rtl/selftest_harness.sv) |
| Tools | Icarus Verilog, Yosys, nextpnr-ice40, and Project IceStorm (icepack, plus iceprog for the physical board) |

See [Official hardware documentation](https://docs.icebreaker-fpga.org/hardware/icebreaker/) and [IceStorm pin information for iCEBreaker](https://github.com/YosysHQ/icestorm/blob/main/examples/icebreaker/icebreaker.pcf) for board details. Before programming, check that the board revision and jumper settings match.

## 1. Specification and pass criteria

| ID | Requirement | Observation and verdict |
| --- | --- | --- |
| FPGA-RST | Pressing the button asserts reset. Start once after stable release | Both LEDs turn off during reset. After release, the design proceeds to a verdict. It restarts after a reset during execution |
| FPGA-PASS | The correct circuit produces a signature of 0xdca2 from 64 responses | Only the green LED lights. The verdict appears on the 68th clock after release and remains until the next reset |
| FPGA-FAIL | Detect the mutant that compares the signature before capturing the last response | Only the red LED lights, since 0xe65c differs from 0xdca2. If both LEDs remain off indefinitely, the test fails |
| FPGA-IMPL | Implement the design for the target device and meet the specified clock constraint | Synthesis and place and route succeed, all pins are assigned, 12 MHz timing passes, and the reports are reviewed |
| FPGA-BOARD | Use the specified bitstreams to test the correct design, negative case, and restart | Observe the green and red results on the board and record the revision and actual measurements |

The two user LEDs on the main board are active low. Identify them separately from the power and CDONE LEDs.

| State | LEDR_N | LEDG_N | Visible indication |
| --- | --- | --- | --- |
| In reset or running | 1 | 1 | Both off |
| Completed successfully | 1 | 0 | Green only |
| Completed with a failure | 0 | 1 | Red only |
| Invalid state | 0 | 0 | Both on (failure) |

The button asserts reset asynchronously. Reset deasserts in sync with the clock. The reset synchronizer's initial zero values after power-up depend on iCE40 configuration-time initialization. The circuit has no button debouncer. Press and release the button steadily in manual testing. If a product must tolerate contact bounce, add verification for that requirement. RTL simulation does not reproduce physical metastability or reset timing.

## 2. Verify the RTL before using a board

Run the commands from the repository root in a POSIX environment. Create a fresh output directory. First verify the expected results, mutants, and coverage of the standalone circuit.

```sh
python3 examples/local-synth-testbench/run.py --out artifacts/fpga-core-check
```

Then compile the board top for the correct design (MUTATION=0) and mutant (MUTATION=7) and check the external pins. Mutant 7 introduces a fault in the existing circuit's final signature comparison. Keep the expected signature independent so the test detects the fault in the DUT.

```sh
set -eu
ex=examples/manual-fpga-icebreaker
core=examples/local-synth-testbench/rtl
out=artifacts/fpga-rtl
mkdir "$out"
for m in 0 7; do
    expected=1
    if [ "$m" = 7 ]; then expected=0; fi
    iverilog -g2012 -s board_tb -Pboard_tb.MUTATION="$m" \
        -Pboard_tb.EXPECT_PASS="$expected" -o "$out/test-$m.vvp" \
        "$core/alu_unit.sv" "$core/selftest_harness.sv" \
        "$ex/icebreaker_selftest.sv" "$ex/board_tb.sv"
    vvp "$out/test-$m.vvp" > "$out/test-$m.log"
    grep -Fx "PASS FPGA_BOARD expected_pass=$expected" "$out/test-$m.log"
done
```

Expect the correct design to light green and the mutant to light red. Both tests pass when they observe their designated behavior. Also verify that the testbench exits with a nonzero status when the correct-design expectation is applied to the mutant. A build failure or timeout does not count as fault detection. These tests also check result retention after completion, reset during operation, and restart. The simulation clock period supports functional checking. Measure the board clock separately.

## 3. FPGA synthesis and functional netlist checks

Set up an environment with native Yosys, nextpnr-ice40, and IceStorm, such as [OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build). Use synth_ice40 to map the design to FPGA LUTs, flip-flops, and other primitives. The existing generic gate synthesis uses a different target. Build the correct and mutated designs in separate directories. Run the same testbench on both functional netlists after mapping.

```sh
set -eu
ex=examples/manual-fpga-icebreaker
core=examples/local-synth-testbench/rtl
out=artifacts/fpga-icebreaker
mkdir "$out"
yosys -V > "$out/yosys-version.txt"
nextpnr-ice40 --version > "$out/nextpnr-version.txt" 2>&1
cells="$(yosys-config --datdir)/ice40/cells_sim.v"
test -f "$cells"

for m in 0 7; do
    d="$out/mutation-$m"
    mkdir "$d"
    expected=1
    if [ "$m" = 7 ]; then expected=0; fi
    yosys -l "$d/synthesis.log" -p "
        read_verilog -sv $core/alu_unit.sv $core/selftest_harness.sv $ex/icebreaker_selftest.sv;
        chparam -set MUTATION $m icebreaker_selftest;
        synth_ice40 -top icebreaker_selftest -json $d/design.json;
        check -assert;
        stat;
        write_verilog -noattr $d/mapped.v
    "
    iverilog -g2012 -DMAPPED_NETLIST -s board_tb \
        -Pboard_tb.EXPECT_PASS="$expected" -o "$d/mapped.vvp" \
        "$cells" "$d/mapped.v" "$ex/board_tb.sv"
    vvp "$d/mapped.vvp" > "$d/mapped.log"
    grep -Fx "PASS FPGA_BOARD expected_pass=$expected" "$d/mapped.log"

    nextpnr-ice40 --up5k --package sg48 --freq 12 --seed 1 \
        --json "$d/design.json" --pcf "$ex/icebreaker.pcf" \
        --asc "$d/design.asc" --report "$d/implementation.json" \
        > "$d/implementation.log" 2>&1
    icepack "$d/design.asc" "$d/design.bin"
    test -s "$d/design.bin"
done
```

Review synthesis warnings, mapping, and resources. Check the 12 MHz requirement, maximum frequency, pin assignments, resources, and unanalyzed paths in the place-and-route logs and reports. Use tool settings that reject timing failures and unassigned pins. nextpnr timing analysis alone does not guarantee setup and hold at every I/O, reset release timing, or board signal integrity. The exercise has no external synchronous interface. The functional netlist simulation uses no post-route SDF delays.

Generating a bitstream leaves board operation to be checked on hardware. Measured timing and resource utilization were unavailable in the initial record.

## 4. Optional physical board verification

Perform this stage only if an iCEBreaker board is available. Identify the connected device, check the current flash contents, and establish how to recover them if needed. The standard iceprog command changes the contents of the onboard SPI flash. Limit programming to the intended iCEBreaker board.

Program the correct design first. Physical programming is a manual step outside the automated regression.

```sh
iceprog artifacts/fpga-icebreaker/mutation-0/design.bin
```

| Operation | Expected result |
| --- | --- |
| After startup, press and hold the user button | Both LEDs off |
| Release the button | Only green lights. The verdict takes about 5.7 microseconds, so the intervening off period is too short to see. |
| Press and release it again | The same result reappears |
| Power the board off and on | Configuration succeeds and operating the button produces the same result |

Next, program the mutant on the same board and repeat the operations. Only the red LED should light.

```sh
iceprog artifacts/fpga-icebreaker/mutation-7/design.bin
```

The test fails if both versions produce the same result or both LEDs remain off. Check the clock, pins, reset, bitstream, and self-test circuit in that order to isolate the cause. Finally restore the intended correct bitstream and confirm it operates correctly. Use simulation for conditions lasting only a few cycles, such as a reset during execution. If hardware testing requires these conditions, use an external stimulus generator and observation equipment.

## 5. Evidence and scope limits

- Save the RTL commit, tool versions, input RTL and PCF, place-and-route seed, and SHA-256 hashes of the correct and mutant netlists and bitstreams.
- Retain logs and implementation reports. For hardware tests, record board revision and unit, environment, run count, and observed LEDs. Record separately whether simulation, implementation, or testing on hardware was not run.
- A 16-bit signature can alias. A green LED for the correct bitstream gives limited evidence. It does not cover every ALU input, FPGA resource, timing path, or board function.
- BRAM, DSP, PLL, external memory, high-speed I/O, and recovery after failed reconfiguration are outside this exercise. For a product, add tests for the actual primitives and board specification.

This example has a standalone, board-specific automated regression and a separate manual hardware exercise. It is tracked separately from [Shared regression](../../tools/REGRESSION.md), common lint, and automatic kirimasim selection. Their registered and executed counts therefore remain unchanged. Board sources reside outside the shared DUT rtl directory. For FPGA implementation tool roles and command syntax, see [Official nextpnr documentation](https://github.com/YosysHQ/nextpnr) and [iCE40 constraint format](https://github.com/YosysHQ/nextpnr/blob/main/docs/ice40.md).
