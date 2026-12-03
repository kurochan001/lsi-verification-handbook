# Read correction and scrubbing in an ECC memory

[日本語](README.ja.md)

Integrate the existing [8-bit SECDED](../local-ecc/README.md) into a new small-capacity memory. Verify read correction, write-back of correction values, cyclic correction (scrubbing), conflicts with normal writes, and notification of uncorrectable errors. The Python reference computes expected values from its independent set of codewords and their distances. It does not read syndrome values from the RTL.

## Priority between normal accesses and periodic scrubbing

Normal reads and scrubbing check the same encoded memory. They write back the corrected codeword only when the error is correctable.

```mermaid
flowchart TD
  accTitle: Priority between normal accesses and periodic scrubbing
  accDescr: Normal reads and scrubbing check the same encoded memory. They write back the corrected codeword only when the error is correctable.
  M["13-bit codeword memory"] --> R["Normal read and decode"]
  M --> S["Scrubbing and decoding of the patrol address"]
  R --> C["Notifying correctable and uncorrectable errors"]
  S --> C
  R --> W["Repair write candidates"]
  S --> W
  N["Normal write"] --> P["Resolving updates on the same edge by priority"]
  W --> P --> M
```

The update priority order, from lowest to highest, is scrub repair, read repair, normal write, and test fault injection. The figure does not represent a specific single-port SRAM configuration.

| Scenario to check | Expected behavior | Primary comparison |
| --- | --- | --- |
| 1-bit error | Correct and write back via read or scrub | Re-read after repair |
| 2-bit error | Notify and do not modify the codeword | Retain as uncorrectable |
| Conflict with normal write | Normal write takes precedence over repair | Codeword after update |

## Function and priority

The width is 8 bits for data and 13 bits for the code word, with two depth configurations of 4 or 8. Reset initializes the entire memory to 0. Read data is a combinational output for the current address, and `rd_en` enables the correction and uncorrectable flags.

On a single-bit error read, the corrected value is written back at that edge. At each edge where scrubbing is enabled, the circular address advances by one, a single-bit error is repaired, and the result is output to the next cycle's notification. Two-bit errors are reported, and the stored code word is not modified.

The priority order for the same edge, from lowest to highest, is "scrub repair → read repair → normal write → fault injection for testing". Verify that normal writes are not overwritten with stale scrub values. Injection is an XOR with the codeword before the edge; it is not a product software interface. A normal read concurrent with a write returns the value before the write.

## Tests and how to run them

Requires 11 targets each: single-bit errors at all 13 bit positions, representative two-bit errors, post-correction re-reads, uncorrectable error retention, scrubbing wraparound, write/read conflicts, and resets. Distinguish between exhaustive checking of the original ECC unit example and scenario checking of this memory-integrated example.

The four mutants omit scrub writeback, let a scrub overwrite a normal write, suppress the uncorrectable-error notification, or omit writeback after a corrected read.

```sh
python3 examples/local-ecc-memory/run.py --out artifacts/ecc-memory
python3 examples/local-ecc-memory/run.py --profile nightly
python3 -m unittest discover -s examples/local-ecc-memory/tests -v
```

Use [Shared procedure](../local-common/README.md). Both profiles include directed scenarios. Smoke adds 50 operations, and nightly adds 400 operations for each of three seeds. Each random operation writes a word, injects zero to two bit errors, and reads the word back. Varying the history exercises faults within the stated guarantee. The total JUnit count for the two configurations is 14/18.

Arbitrary faults of 3 bits or more, characteristics of actual SRAM macros, failure rates, product design of scrub cycles, compliance with functional safety standards, and MBIST and manufacturing tests are out of scope. It is not a verification that it can be implemented in a specific single-port SRAM, but an operational model with two decode paths for scrub and read.
