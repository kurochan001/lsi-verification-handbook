# Guidelines for writing synthesizable RTL

[日本語](synthesizable-rtl-guidelines.ja.md)

Write synthesizable RTL so it both simulates correctly and infers the intended registers, combinational logic, and memories. First identify the ASIC or FPGA target, synthesis tool and language support, cells and memories, clocks, resets, and constraints. See [Writing an LSI specification](lsi-specification-writing.md) for preparing the specification and [Lint and warning management](lint-and-waivers.md) for running static checks.

The following rules serve as a starting point for new RTL and change reviews. Check target-specific features such as FPGA initialization and memories in the selected implementation flow. Existing RTL in this repository does not necessarily follow every convention in this guide.

## 1. Define the synthesis target before writing RTL

| What to decide | Information to record |
| --- | --- |
| Synthesis scope | Top module, source list, includes, defines, parameters, and supported language features |
| Target technology | ASIC cells and memories, FPGA device and RAM/DSP resources, and IP blocks and revisions |
| Operating conditions | Clocks and generated clocks, frequency, I/O constraints, timing exceptions, reset, power, and test modes |
| Configuration | Legal and prohibited configurations, including width one, minima and maxima, depth one, non-powers of two, and options present or absent |
| Checks | Owners and entry points for lint, simulation, synthesis logs and inference results, equivalence, STA, and CDC/RDC |

Passing generic synthesis without a technology library does not establish cell mapping, timing closure, or power. Isolate implementation-dependent constructs whose behavior differs between ASIC and FPGA, and document the rationale.

## 2. Assign combinational values on every path

- In SystemVerilog, use `always_comb` for combinational processing and `assign` for simple expressions. When using an existing `always @*`, also check sensitivity and complete assignment.
- Use blocking assignments `=` for combinational calculations and compute temporary values before they are read. Define outputs and temporaries on every branch.
- Assign defaults first or assign on every if/case path to avoid unintended latch inference. If a latch is intentional, document its purpose, hold condition, timing, and selected cell.
- Avoid combinational loops that feed an output back into itself or another combinational output. Also check the synthesis log and structural analysis.

Distinguish the following constructs.

```text
logic flag = expression;    // Variable initialization, evaluated once.
assign flag = expression;   // Continuous assignment, reevaluated when an input changes.
```

Writing `always_comb` alone does not resolve latches, width problems, or incorrect priority. Inspect what the tool actually inferred.

## 3. Specify clocks, resets, and enable conditions for state

Use nonblocking assignments `<=` for state updates. Design each register to use pre-update values on the same edge, independently of statement order. If a temporary calculation uses `=`, distinguish it from stored state and review assignment order and where the value is read.

Give each register a single driver. Multiple always blocks, initial blocks, or continuous assignments must not drive the same register. Keep reset and normal updates in the same sequential process. `always_ff` helps express sequential intent. Check what the selected tool enforces.

The following counter uses an active-low synchronous reset and a clock enable. In this example, WIDTH ranges from 1 to 32 and the counter wraps to zero after its maximum value. A circuit requiring saturation needs different behavior.

```systemverilog
module counter_ce #(parameter integer WIDTH = 8) (
    input  logic clk,
    input  logic rst_n,
    input  logic enable,
    output logic [WIDTH-1:0] count
);
    always_ff @(posedge clk) begin
        if (!rst_n)
            count <= '0;
        else if (enable)
            count <= count + WIDTH'(1);
    end
endmodule
```

A clocked process that does not update a register on one branch intentionally holds its value. A missing assignment in combinational logic can infer a latch. Keep this distinction clear by avoiding unnecessary self-assignments.

## 4. Express width, signedness, and truncation explicitly

| Aspect | Rules and review points |
| --- | --- |
| Constants and expression widths | Avoid unintended 32-bit evaluation or sign extension when mixing unsized constants and integers. Specify widths and types |
| Addition and subtraction | Widen operands before the operation when carry, borrow, or overflow must be retained. Widening a narrow result afterward cannot recover lost bits |
| Signedness | Check signed and unsigned types, including those of concatenations, part selects, and ternary expressions. `$signed` does not increase a value's width |
| Shifts | Check `>>` versus `>>>`, signedness and width of the left operand, and shift amounts of zero or at least the operand width |
| Narrowing and rounding | Identify discarded bits and specify rounding, saturation, or wraparound. Select an explicit result bit range |
| Arithmetic hardware cost | Check whether multiplication, division, variable shifts, and large loops fit the area, delay, and DSP resource budgets |

The next example widens addition by one bit, separates carry from the lower result bits, and provides AND as a separate operation. For op=2 or 3, this illustrative specification sets invalid=1 and the output to zero.

```systemverilog
module decode_and_add #(parameter integer WIDTH = 8) (
    input  logic [WIDTH-1:0] a, b,
    input  logic [1:0] op,
    output logic [WIDTH-1:0] result,
    output logic carry, invalid
);
    logic [WIDTH:0] sum_ext;
    always_comb begin
        sum_ext = {1'b0, a} + {1'b0, b};
        result = '0;
        carry = 1'b0;
        invalid = 1'b0;
        case (op)
            2'b00: begin
                result = sum_ext[WIDTH-1:0];
                carry = sum_ext[WIDTH];
            end
            2'b01: result = a & b;
            default: invalid = 1'b1;
        endcase
    end
endmodule
```

Distinguish inclusive from exclusive bounds in comparisons, and compute address plus length at the width needed to detect overflow. A cast introduced to silence a width warning must preserve any upper bits and signedness needed by the comparison.

## 5. Preserve the intended priority, FSM behavior, and X handling

- The order of an if/else chain establishes priority. Map requests that can occur together, simultaneous updates, and interactions with reset to a specification table.
- Define the handling of unspecified case values, reserved values, and conditions with multiple asserted bits. Avoid `casex` for ordinary decoding because treating unknown bits as wildcards can hide defects. Restrict `casez` wildcards to documented bit positions with a stated rationale.
- Directives such as `unique`, `priority`, or full_case must not implicitly exclude legal combinations. Check the meanings of simulation warnings and synthesis optimizations separately.
- The target flow may re-encode FSM states. If recovery from invalid states must be guaranteed, check the synthesis settings, fault model, and post-synthesis result as well as the RTL default branch.
- `'x` in synthesizable RTL cannot specify that physical hardware outputs an unknown logic value. Document when a don't-care is permitted and align synthesis and verification assumptions. As a general rule, place X/Z detection and case-equality checkers in the verification environment.

Distinguish intervals that require a defined functional value from those where the value is unused, such as valid=0. Check that invalid values are truly unused. Replacing every unknown with zero could hide missing initialization or escaping X values.

## 6. Handle clocks, resets, and asynchronous inputs separately from ordinary data

For normal register retention, use a clock enable as in the example. Avoid constructing a gated clock from unqualified combinational logic such as `clk & enable`. When gating is required, use an implementation supported by the flow, such as an ASIC ICG cell or dedicated FPGA resource or IP, and check clock definitions, test, stopping, and recovery.

Match synchronous or asynchronous reset behavior, polarity, priority, and initial values to the specification and selected cells or IP. Map asynchronous reset release to the conditions in each domain and check recovery/removal timing and RDC separately. Include initialization while clocks are stopped, partial reset, and the first acceptance after release.

A synchronizer on an asynchronous input alone does not ensure short-pulse capture, word coherence, or safe reconvergence. Use [Verifying asynchronous crossings](asynchronous-verification.md) to address the transfer mechanism, minimum spacing, data stability, and synchronizer structure, attributes, placement, and physical constraints.

## 7. Check memories, initial values, and loops for the target technology

| Construct or feature | What to check |
| --- | --- |
| Memory arrays | Check whether synchronous or asynchronous read behavior, port count, write masking, and output registers map to the intended RAM or macro |
| Resetting every memory cell | Clearing an entire array in a loop can infer a large set of flip-flops in place of a RAM. Consider an initialization sequence or tracking valid entries |
| Read/write collisions | Define same-address read-during-write behavior and simultaneous writes through multiple ports. RTL execution order alone does not define the behavior of a physical memory |
| Declaration initializers, initial blocks, and readmem | Some FPGAs can implement these constructs as configuration-time initial contents. They do not substitute for the power-on state of a typical ASIC or for reset during operation |
| for/generate | Define a finite range that the hardware can unroll or implement. A large loop does not automatically execute over multiple cycles |
| Data-dependent iteration | Check termination conditions and the implementation of loops such as while. If needed, use a counter and FSM to spread the operation across multiple cycles |
| Parameters | Check `$clog2` at depth one, zero widths, negative ranges, wraparound at non-power-of-two depths, and overflow in constant shifts. Reject prohibited configurations at build time |

For example, setting address width to `DEPTH <= 1 ? 1 : $clog2(DEPTH)` alone does not make a FIFO work at every depth. Design the supported DEPTH set, pointer wraparound, and empty/full detection together.

[Yosys memory synthesis documentation](https://yosyshq.readthedocs.io/projects/yosys/en/stable/using_yosys/synthesis/memory.html) and [AMD UG901 coding guidelines](https://docs.amd.com/r/en-US/ug901-vivado-synthesis/Coding-Guidelines) explain target resources and inference conditions. Reset and initialization patterns recommended for one FPGA do not automatically apply to an ASIC.

## 8. Separate verification constructs from synthesizable RTL

Keep `#` delays, event waits used as stimulus, force/release, file I/O, randomization, classes, and dynamic verification data structures out of general-purpose synthesizable RTL. A construct accepted in simulation can be ignored, rejected, or interpreted differently in synthesis. For exceptions such as FPGA memory initialization, specify the intended target and use and verify them separately.

Use assertions, bind, `translate_off/on`, and `ifdef SYNTHESIS` to separate verification-only code according to the selected tool's support. Check that conditional compilation preserves functional paths and reset semantics between simulation and synthesis. Save the actual source list, defines, and parameters used for synthesis.

Internal tri-states and cell attributes are also implementation-dependent. For an internal bus implemented with general logic, express the intended multiplexing explicitly. For tri-state or open-drain pins, check the target I/O cells, constraints, and electrical conditions separately.

## 9. Inspect synthesis results after lint

1. Elaborate every mandatory configuration and check unconnected or undriven signals, implicit nets, multiple drivers, width and signedness, combinational loops, and latches.
2. Simulate reset, enables, normal data behavior, and boundary cases, then check required properties using SVA or formal verification.
3. Inspect synthesis logs for ignored constructs, black boxes, unintended constant folding or removal, and changes in inferred latches, RAM, DSPs, and flip-flops.
4. Use equivalence checking or post-synthesis simulation as appropriate to check that synthesis preserves the behavior required by the specification. Align assumptions about initial state, mode, and X values.
5. Check mapping to the actual cells or device, SDC or equivalent constraints, unconstrained paths, STA, and CDC/RDC individually. Zero lint warnings or successful generic synthesis alone cannot establish completion.

This repository's [Shared lint checks](../../examples/local-lint/README.md) tracks changes against known findings. A result that still contains baseline warnings can show no differences while having nonzero warnings. Use [Verilator warning reference](https://verilator.org/guide/latest/warnings.html) to understand rule meanings and inspect the inferred circuit structure. Blanket warning suppression cannot establish that the structure is correct.

Both code examples were checked at widths 1, 8, 16, and 32, giving eight configurations. They passed simulation with an Icarus Verilog 14.0 development build, lint with Verilator 5.052, and generic synthesis with YoWASP Yosys 0.70, which inferred no latches. These checks cover the logic and inferred structures of the two small examples. They do not establish area, frequency, or power on a specific ASIC or FPGA, or verification of every item in this guide.
