# Shared DUT lint checks and warning management

[日本語](README.ja.md)

Load the DUT and shared RTL for every example from [Configuration register](../../tools/lint_targets.json) and run Verilator lint for each top module and parameter configuration. Refer to [Methodology document](../../docs/method/lint-and-waivers.md) for the scope and handling of warnings.

```sh
python3 examples/local-lint/run.py --out artifacts/lint-exercise
# Run only DUT checks
python3 tools/run_lint.py --out artifacts/lint-targets
```

Requires Python 3.10 or later, POSIX, and Verilator 5.052. The configuration is fixed, and the same full set of targets is run even in nightly builds. Select with `--suite all` or `--example local-lint` in the integrated runner. This is a static check distinct from `--suite simulation` or `--suite formal`.

The parent runner makes 12 checks: successful DUT lint, four negative cases for width, latch, implicit net, and missing connection, five for added or resolved warnings, changed source, an unreviewed ledger, and a malformed diagnostic, and two for an actual missing tool and timeout by passing `run_lint.py` a nonexistent or unresponsive Verilator. The latter 2 items confirm that all targets fail for the specified reasons. Place intentional RTL faults in `fixtures`. Exclude them from passing results and functional coverage for the normal DUT. Environment errors are not counted as successful detection of RTL misimplementation.

Logs, results, candidate ledgers, and JUnit for all child configurations under `targets` are saved. Do not add the parent's 12 checks to the child configuration counts as though they represented distinct requirements. Since the initial ledger retains known issues, even with normal termination, `diagnostics.json`'s `clean` can be false.

Failure occurs if there are missing tools, abnormal termination, unparseable warnings, new or resolved warnings, old source or configuration, tool version differences, or incomplete targets. There is no option to automatically update the existing ledger.
