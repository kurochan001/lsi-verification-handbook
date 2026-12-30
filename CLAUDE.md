# Working in this repository

[日本語](CLAUDE.ja.md)

Claude Code reads this file at the start of a task. The [handoff guide](docs/handoff-wsl-linux.md#work-commitments) explains the background and verification procedures.

## Reporting and pushing changes

- Report in Japanese.
- Push only when the user explicitly asks you to commit and push to `main`. Push directly to `main` without creating a branch or pull request.
- During a long task, you may make intermediate local commits.

## Publishing

- Keep personal paths, email addresses and machine names out of tracked files.
- Use open-source simulators. Do not run commercial simulators or include their output. Cite standards by clause number and explain their requirements in your own words.

## kirimasim

- If you find a suspected kirimasim bug, file a bug using the [upstream template](https://github.com/kurochan001/kirimasim/blob/main/.github/ISSUE_TEMPLATE/bug_report.yml) and report the issue number. You can file it without further confirmation.
- Before filing, check existing issues for duplicates, reproduce the problem with a minimal example on the latest `main`, and rule out a testbench race.
- When working on kirimasim, read the UVM result at the top of the *Kirimasim latest* workflow summary. If support has advanced, suggest [running the UVM examples](docs/case-study-kirimasim/README.md#when-kirimasim-supports-uvm).

## Checks before and after changes

```sh
python3 tools/check_docs.py
python3 tools/check_tb_races.py
python3 tools/run_selftests.py --out <new-directory>
```

See the [environment guide](tools/ENVIRONMENT.md) for setup instructions and tool versions.

@AGENTS.md
