# Verification with VCI and SoCLib models

[日本語](vci-soclib-verification.ja.md)

In VCI, observe the command-sending channel and the response-returning channel separately. [SoCLib minimal example](../../examples/local-vci-soclib/README.md) is an entry point that uses the actual CABA `VciRam` and a signal-line model to automatically determine wait states, packets, IDs, and resets. You can learn by comparing with the existing [APB, AHB, and AXI examples](../../examples/README.md#buses-registers-and-addressing).

## Determine the model granularity first.

[SoCLib](https://www.soclib.fr/trac/dev) is a library of SoC models in SystemC. [CABA description rules](https://www.soclib.fr/trac/dev/wiki/WritingRules/Caba) describes how to write cycle- and bit-accurate models. This example compiles the implementation directly. We do not introduce the build environment for the entire legacy SoCLib or the CPU toolchain, narrowing the scope to the RAM target.

| Items to verify | Selection targets and criteria |
| --- | --- |
| Bus acceptance, holding, and response | Observe the CABA physical signals and clock, and compare at the time of acceptance |
| Memory contents and partial writes | Cross-check byte-level independent models with readout results |
| Software execution from the CPU | Prepare a separate configuration including the CPU, ROM, interconnect, and execution code |
| Synthesis, STA, and RTL code coverage | Prepare separate RTL and implementation environments |

We do not treat the model's behavioral match as confirmation of RTL or product performance, timing, or standard compliance.

## Separate acceptance from completion

In SoCLib VCI, we accept command cells with `cmdval && cmdack` and response cells with `rspval && rspack`. `eop` is at the end of a command packet, and `reop` is at the end of a response packet. Also cross-check the response IDs corresponding to `srcid`, `trdid`, and `pktid`. Follow [SoCLib VCI rules](https://www.soclib.fr/trac/dev/wiki/VciProtocol) for addresses and byte enables. Check any assumptions inherited from other bus protocols before using them.

```mermaid
sequenceDiagram
  accTitle: VCI multi-cell read and response wait
  accDescr: Accept one read command, wait for the response, then accept multiple cells and complete at the end.
  participant I as Initiator
  participant T as RAM target
  I->>T: Read cmdval and cmdack, for 2 cells of plen
  T-->>I: rspval at the start, reop=0
  Note over I,T: Hold response data, ID, and end-of-packet flag while rspack=0
  I->>T: rspack=1, accept first cell
  T-->>I: Final response: rspval and reop=1
  I->>T: rspack=1, packet completion
```

`plen` is the byte count; in this example, specify cell count × 4 or × 8. One read command returns 1/2/4 response cells, and one write command returns one response cell from 1/2/4 command cells. Using the command cell count directly as the expected response count causes missed responses or premature completions to go unnoticed. Keep separate counts for packets, cells, completed operations and aborted operations. At the end, also verify `packets_accepted = completed + reset_aborts`.

## Mapping to verification items

| Condition | Stimulus | Observation and pass conditions |
| --- | --- | --- |
| Partial write | After all bits are 1, update only each byte | Only valid bytes change; invalid bytes retain their original values |
| Two regions and endpoints | Access both regions and each final word | Contents do not mix between regions, and endpoints can be read back |
| Packet | 2 or 4 cells, with a gap between write cells | All cells and the tail match, with no early response |
| Command wait | Present the next command during a read response | Hold the command, address, data, attributes, and ID until acceptance (a driver-side check. A DUT fault does not cause this check to fail.) |
| Response wait | After observing the response, insert a wait of 0 to 5 cycles for `rspack=0` | Retain the response value, ID, error, and last flag |
| Unassigned | Send a single cell to the unassigned state | Verify the error and return ID, and retain the existing RAM contents |
| Reset | Inject during a write in progress or while waiting for a response | Record an incomplete operation as an interruption, and ensure no residual responses remain after resumption |

In SoCLib, bit 0 of BE corresponds to the least significant byte of the data This example aligns addresses to cell boundaries and changes only the byte enables (BE) for partial writes. Because the number of response cells varies depending on the combination of read BE and `plen`, if you intend to test partial reads, add the planned count and the definition of valid bytes beforehand.

The `VCI_COMMAND_HOLD` check that compares command holding is a test that observes signals driven by the initiator-role driver. The only check that verifies the holding behavior of the target DUT is one that observes the response signals driven by the DUT. The execution example verifies that each check fails due to a DUT mutation that changes the response while waiting, and a driver mutation that changes the command while waiting.

Directed tests exercise every condition. Random tests combine widths, IDs, wait states, data, and packet lengths. Adding random seeds does not replace the determination of whether the mandatory goals have been achieved. When increasing the number of cross products, also refer to [How to select combinations](cross-test-selection-walkthrough.md).

## Incorporation of external models and detection capability

Do not assume external code is correct; verify with independent expected values. The truncation of the 64-bit partial write found in this example can be reproduced with a short operation sequence of all bits 1 → lower 1 byte update → read. By retaining both the execution using the original code and the execution using the modified code, verify the necessity of the modification and the detection capability of the checker.

Record the source, revision, file list, original hash, changes, and license, and cross-check the contents of the included version at execution time. Maintain upstream license notices and distinguish them from the textbook's own code. When updating SoCLib at a later date, re-execute the original counterexample, mutations, and functional goals with the new version.

When extending to the CPU and interconnect, add arbitration among multiple initiators, the number of concurrent in-flight requests, ID routing, address assignment, boot code, and reset ordering to the verification plan. Passing the minimal example does not directly carry over to passing the higher-level SoC.
