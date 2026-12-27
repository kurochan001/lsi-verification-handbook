# Checking documentation and tool quality

[日本語](QUALITY.ja.md)

[`check_docs.py`](check_docs.py) checks the README, methodology guides, examples, glossary, and FAQ together. It checks document structure and references. Review technical accuracy separately and run examples to check their behavior.

## Documentation checks

Keep the English document (for example, `README.md`) and its Japanese edition (`README.ja.md`) in the same directory, with a link in each direction. The check verifies the language links and the presence of both versions of each figure. It also compares the number of FAQ questions and glossary terms across editions and follows same-language links from each README to every published Markdown document.

Prepare [Documentation environment](ENVIRONMENT.md) before running the checks.

```sh
python3 tools/setup_environment.py --profile docs --out artifacts/toolchains/docs
artifacts/toolchains/docs/python/bin/python tools/check_docs.py --out artifacts/documentation
```

The scope includes tracked Markdown and newly added Markdown that Git does not ignore. `artifacts/` and `node_modules/` are excluded. Use `--root` for the Git working tree to check, `--node` for the Node.js executable, and `--timeout` for the diagram check timeout. Use a new output directory for each run.

| Checks | Failure conditions |
| --- | --- |
| Internal links | Missing files, directories without a target file, targets outside the Git candidate list, and references outside the repository |
| Headings and anchors | A Markdown link points to a missing destination. Also checks Japanese headings, suffixes on duplicate headings, and explicit HTML anchors |
| Tables and code fences | Inconsistent column counts in pipe tables or unclosed code fences |
| Glossary | Empty or duplicate glossary names in a table whose first column is “Term” |
| FAQ | Duplicate, missing, or out-of-order question numbers starting at `Q1.` |
| Mermaid | Failure to parse diagrams with the pinned Mermaid version, inability to run the parser, or a mismatch between planned diagrams and results |
| Input revisions | Changes during the run to documents, link targets, checker code, or the list of Markdown files |

Mermaid syntax checks run locally under Node.js. Documents are not sent to an external rendering service. Parsing alone does not establish readability. The pinned version can also be newer than the one GitHub uses, so a diagram type added to Mermaid recently can pass here and still fail on GitHub. When a figure changes, render it on GitHub or in a local preview and check the layout for overlapping text. These checks do not test external URL availability, execute code examples in the documents, or cover every GitHub-specific Markdown extension.

`documentation-check.json` records the counts of documents, tables, diagrams, terms, and questions and any document issues. `mermaid.json` records per-diagram results, and `mermaid.log` holds the raw log. Use the common `manifest.json`, `summary.json`, and `junit.xml` files to check the planned inventory, input SHA-256 hashes, completion, and verdict. A missing parser or missing result causes a nonzero exit. The checker cannot pass by reporting zero diagrams.

The `document_read_sha256` field in `documentation-check.json` also stores the hash of the exact document bytes that were parsed. If a document is saved again before the manifest is written, differing hashes at read time and recording time fail the check. Hash the original bytes, including line endings such as CRLF, so a result from an old document cannot be accepted with a hash from a newer one.

<a id="セルフテスト"></a>

## Self-tests

```sh
# Tools only. Also requires Python and Node.js dependencies for the documentation
artifacts/toolchains/docs/python/bin/python tools/run_selftests.py \
  --scope tools --out artifacts/tool-selftests

# Tests from every example and tools/tests. Requires the full environment, native tools, and ngspice
export PATH="$PWD/artifacts/toolchains/native/install/bin:$PWD/artifacts/toolchains/full/formal/bin:$PWD/artifacts/toolchains/ngspice/install/bin:$PATH"
export COCOTB_PYTHON="$PWD/artifacts/toolchains/full/python/bin/python"
artifacts/toolchains/full/python/bin/python tools/run_selftests.py \
  --jobs 2 --timeout 600 --out artifacts/all-selftests
```

[`run_selftests.py`](run_selftests.py) explicitly enumerates `examples/*/tests` and `tools/tests` and launches unittest for each group. `--scope tools` selects only the latter. It rejects empty tests, skips, failures, timeouts, and missing results. The top-level `tests.json` records groups and test counts. Each group log records the actual test names and results. On SIGTERM or SIGINT (Ctrl-C), the runner stops the active group and returns 143 or 130, respectively. This checks the test infrastructure separately from running every design example in a simulator.

Alongside the test code, the runner fixes the list and hashes of all tracked repository inputs and new inputs that Git does not ignore. Even if every test passes, the runner rejects the result if a reference model, RTL, requirement, configuration, document, or other input changes, appears, or disappears during execution. `--scope tools` keeps the same input scope because its tests also read example implementations and documentation. The explicit output directory and Git-ignored generated files such as `artifacts/` and caches are excluded.

The tool tests exercise broken links, invalid diagrams, falsely empty parse results, wrong tool versions, failed setup, a checkout at the wrong commit, missing or malformed plans and JUnit, child evidence that points outside or back to its parent, stale sources, and child cleanup on interruption. The case study's [Reference tools](README.md#case-study-reference-tools) require the original project layout and run outside this selection.

[`test_documented_recipes.py`](tests/test_documented_recipes.py) extracts Python blocks from the PicoRV32, OpenTitan, and random-search exercises and runs them normally and with `-O`, `-OO`, and `PYTHONOPTIMIZE=1`. The tests check that build failure, irreproducible input, duplicate queries, and an empty dependency record cannot pass, and that the expected successful results are accepted. Test doubles stand in for external tools, parsers, and Git. These results cover the documented recipes without running upstream full DV or an actual CPU.

On changes, [Quality CI](CI.md) checks documentation, tools, and representative RTL. Nightly CI runs all self-tests and [Nightly regression for all examples](REGRESSION.md).
