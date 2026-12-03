# Exercise: find duplicate random inputs and replay a failing case

[日本語](random-search-management-walkthrough.ja.md)

Try [Explanation of exploration management](random-search-management.md) with an existing FIFO generator and a reduced AXI4-Stream example. This is not an exercise to implement a new search service or CI registration. Verify classification of generation conditions and actual inputs, saving of failures, and new RTL execution from fixed inputs.

Execute sequentially in the same shell from the repository root. Use Python 3.10 or later, and prepare `iverilog` and `vvp` for Icarus in PATH for Exercise 2. No additional Python packages are required. The documented steps have been verified with Python 3.13.15, macOS arm64, and Icarus Verilog 14 series.

```mermaid
flowchart TD
  accTitle: Two paths and artifacts of the random search exercise
  accDescr: Exercise 1 generates only FIFO inputs, classifies duplicates, and saves them to JSON. Exercise 2 runs AXI4-Stream RTL to reduce failures, saves fixed inputs, and replays them for new builds.
  S["Manual exercise"] --> F["Exercise 1: Generate FIFO<br/>inputs five times"]
  F --> J["input-records.json and related files<br/>Classify duplicates in generation conditions<br/>and inputs"]
  S --> A["Exercise 2: AXI4-Stream<br/>Reproduce and minimize on RTL<br/>Keep all trials in discovery"]
  A --> C["Reduce 25 operations to one<br/>Store the input and its provenance in the corpus"]
  C --> R["Build from scratch with fixed-replay<br/>Check the original RTL and mutation ID 3"]
```

The two branches are separate topics. FIFO classifies input generation, and AXI4-Stream verifies RTL execution and replay of fixed inputs. Mutation ID 3 is a single faulty implementation. The exercise checks two results, one for the correct RTL and one for that mutation. Map the steps below to the list of artifacts at the end.

<a id="1-fifoの入力生成で重複を分類する"></a>

## 1. Classify duplicates in FIFO input generation

Generate inputs from existing [`random_vectors()`](../../examples/local-fifo/run.py). This section only classifies inputs; it does not perform RTL simulation or coverage measurement.

Specify Python with `RANDOM_TOUR_PYTHON` and a new output destination with `RANDOM_TOUR_DIR`. Do not specify an existing directory as the output destination; keep the first attempt and retries separate.

```sh
set -e
search_py="${RANDOM_TOUR_PYTHON:-python3}"
search_out="${RANDOM_TOUR_DIR:-$PWD/artifacts/random-search-tour}"
test ! -e "$search_out"
mkdir -p "$search_out"
"$search_py" - "$search_out" <<'PY'
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def digest(value):
    encoded = json.dumps(value, sort_keys=True, separators=(',', ':'),
                         ensure_ascii=True, allow_nan=False).encode('utf-8')
    return hashlib.sha256(encoded).hexdigest()

out = Path(sys.argv[1])
source = Path('examples/local-fifo/run.py').resolve()
spec = importlib.util.spec_from_file_location('fifo_duplicate_tour', source)
fifo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fifo)
generator = dict(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                 python=sys.version, rng='random.Random')
requests = [('A1', 17, 3, 16), ('A2', 17, 3, 16), ('B1', 18, 3, 16),
            ('C1', 17, 8, 16), ('D1', 17, 3, 17)]
records, seen = [], {}
for attempt, seed, depth, cycles in requests:
    config = dict(depth=depth, width=8)
    generation = dict(schema='fifo-generation-v1', generator=generator,
                      config=config, seed=seed, cycles=cycles)
    key = digest(generation)
    vectors = fifo.random_vectors(depth, 8, seed, cycles)
    payload = dict(schema='fifo-cycle-v1', config=config,
                   fields=['rst_n', 'wr_en', 'rd_en', 'wr_data'],
                   timing='one row per fifo_tb cycle, including reset and drain',
                   vectors=vectors)
    records.append(dict(attempt_id=attempt, generation=generation,
                        generation_key=key, input_key=digest(payload),
                        duplicate_of=seen.get(key), input=payload))
    seen.setdefault(key, attempt)

require(len(records) == 5, 'attempt count differs')
require(len({r['generation']['seed'] for r in records}) == 2, 'seed count differs')
require(len({r['generation_key'] for r in records}) == 4, 'generation uniqueness differs')
require(len({r['input_key'] for r in records}) == 4, 'input uniqueness differs')
require(records[1]['duplicate_of'] == 'A1', 'duplicate origin differs')
require(records[0]['input'] == records[1]['input'], 'same request generated different inputs')
require(all(r['duplicate_of'] is None for r in records[2:]), 'unexpected duplicate')
summary = dict(success=True, attempts=5, seed_values=2,
               generation_conditions=4, inputs=4, rtl_executed=False)
(out / 'input-records.json').write_text(json.dumps(records, indent=2) + '\n')
(out / 'input-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
for r in records:
    print(r['attempt_id'], r['generation_key'][:12], r['input_key'][:12],
          'duplicate_of=' + str(r['duplicate_of']))
print(json.dumps(summary))
PY
```

A1 and A2 have matching generation conditions and inputs; the other three differ. There are two types when counting only by seed value, but four types when including generation conditions and inputs that encompass configuration and length. Retain the A2 attempt record and do not delete the intended regeneration. Hash display shows the first 12 digits, but all digits are used for matching and storage.

This `generation_key` is for classifying the generator in this example. The record omits the DUT, checker and simulator run conditions, so it cannot justify reusing a prior RTL pass. Retain every cycle in the input JSON. Include reset and the final drain when deciding whether inputs are identical.

To verify reproducibility in a separate process, run the published procedure in a different `RANDOM_TOUR_DIR` and compare the generation conditions, inputs, and full-digit hashes of both `input-records.json` files. If the Python version or generator version changes, they may not match. Do not claim a match by rewriting the hash to a new value.

<a id="2-axi4-streamの失敗を保存し固定入力として再生する"></a>

## 2. Save the AXI4-Stream failure and replay it as a fixed input

### Reduce the failure

Run the existing [Reduced example](../../examples/local-failure-reduction/README.md). Use the normal RTL and mutation 3, which inverts bit 0 of the output data. This is a tutorial that includes operations to reliably reproduce defects, rather than an example for measuring the performance of unknown bug exploration.

```sh
"$search_py" examples/local-failure-reduction/run.py --seed 17 \
  --out "$search_out/discovery"
```

Save the original 25 operations, the minimized `reproducer.json`, and the vectors, logs, VCDs, and source hashes for all trials. With seed 17, nine RTL runs reduced the failing input to the following single operation. This is the result for this version and configuration and does not guarantee the shortestness among all candidates.

```json
[{"op": "beat", "data": 0, "keep": 1, "last": 0}]
```

Since TKEEP bit 0 is 1, the inverted bit belongs to a valid byte and is a comparison target of `AXIS_DATA`. `rows()` creates an initial reset and drain in addition to this operation. This is not a reproduction condition that feeds only the saved single operation into the DUT without initialization.

### Save the input in the corpus and replay it in a fresh build

Copy the reduced results to `corpus/AXIS-DATA-001.json`, and leave the correspondence with the original evidence in `case.json`. Do not call random sequence generation; convert the saved operations into vectors using [`rows()`](../../examples/local-failure-reduction/run.py). Use [Common execution and judgment processing](../../examples/local-exploration-common/evidence.py) to build the current sources from scratch.

```sh
"$search_py" - "$search_out" <<'PY'
import hashlib
import importlib.util
import json
import shutil
import sys
from pathlib import Path

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

base = Path(sys.argv[1]).resolve()
discovery = base / 'discovery'
original_summary = json.loads((discovery / 'summary.json').read_text())
require(original_summary['success'] and original_summary['complete'], 'discovery did not succeed')
require(original_summary['planned'] == 6, 'discovery plan differs')
corpus = base / 'corpus'
corpus.mkdir()
fixture = corpus / 'AXIS-DATA-001.json'
shutil.copyfile(discovery / 'reproducer.json', fixture)
shutil.copyfile(discovery / 'manifest.json', corpus / 'source-manifest.json')
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
meta = dict(schema='axis-fixed-case-v1', case_id='AXIS-DATA-001',
            depth=2, data_width=32, keep_width=4, checker='AXIS_DATA',
            input_mode='saved actions; initial reset and drain supplied by rows()',
            fixture_sha256=sha(fixture), original_actions_sha256=sha(discovery / 'original.json'),
            origin_manifest_sha256=sha(corpus / 'source-manifest.json'),
            normal_expected='pass', mutation3_expected='detected')
metadata = corpus / 'case.json'
metadata.write_text(json.dumps(meta, indent=2) + '\n')
require(sha(fixture) == json.loads(metadata.read_text())['fixture_sha256'], 'fixture hash differs')
actions = json.loads(fixture.read_text())
require(actions, 'empty saved actions')

source = Path('examples/local-failure-reduction/run.py').resolve()
spec = importlib.util.spec_from_file_location('fixed_axis_tour', source)
reducer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reducer)
parser = reducer.E.parser('Replay a saved case', 'fixed-axis-tour')
args = parser.parse_args(['--seed', '0', '--out', str(base / 'fixed-replay')])
reducer.E.validate(parser, args)
evidence = reducer.E.Evidence('fixed-axis-tour', args,
    [source, fixture, metadata, corpus / 'source-manifest.json', *reducer.E.axis_inputs()],
    meta, ['normal-rtl', 'known-bad-rtl'])
sim = reducer.E.AxisSimulator(evidence)
vectors = reducer.rows(sim.plugin, actions)
normal = sim.execute('normal-rtl', vectors)
bad = sim.execute('known-bad-rtl', vectors, 3, 'AXIS_DATA')
evidence.check('normal-rtl', normal['status'] == 'pass', normal['message'])
evidence.check('known-bad-rtl', bad['status'] == 'detected', bad['message'])
sim.save()
raise SystemExit(evidence.finish())
PY
```

The seed field of the existing parser is recorded as 0, but this replay does not use random numbers. Normal RTL requires independent comparison, scheduled count, normal completion, and waveforms. For mutations, verify non-zero exit, the sole expected `AXIS_DATA`, and no normal completion record. Do not treat build failure, timeout, different label, or missing waveform as detection success.

This comparison is against the existing intended mutations and the original normal RTL. For product bug fixes, specify the defective commit and the fix commit, and re-confirm the original long sequence and surrounding configuration in addition to the same fixed input.

### When moving to permanent regression tests

The `corpus/` created here is exercise output outside Git management. This is not the result of automatic registration into the integrated CI. When making permanent, perform the following.

1. Move the input and metadata to the project's version-controlled test assets. Link large evidence to a storage location with a retention period.
2. Register the fixed case ID `AXIS-DATA-001` in the runner schedule and set normal RTL comparison and completion as the standard pass condition.
3. Map to the original requirement, bug report, and execution IDs before and after the fix, and detect untriggered cases and missing results in CI.
4. Do not exclude mandatory regression cases from the selection target solely based on bin overlap, and maintain the exploration of related configurations and new seeds.
5. Retain fixed inputs and judgment processing even after PASS. When a short regression temporarily skips a test, track its regular schedule, last run, and maximum permitted interval between runs. A previous PASS does not justify permanent exclusion.

| Saved items | Content to read |
| --- | --- |
| `input-records.json` | Generation conditions for 5 trials, complete inputs, hashes, and duplicate targets |
| `input-summary.json` | Cross-checking of 4 generation conditions and 4 inputs. Not the number of RTL passes. |
| `discovery/` | The original 25 operations, reduced sequence, accepted and rejected search attempts, and records of every run, source, and tool |
| `corpus/` | Fixed inputs, mapping to the original version and inputs, expected results, and hashes. |
| `fixed-replay/` | Fresh build, separate verdicts for correct RTL and mutant, and the inputs, logs, waveforms, and JUnit results for each |

In addition to the logs and inputs of `discovery/`, also retain the corresponding source, tools, and external dependencies. It is not possible to restore the original execution using only `case.json` or the hash list. Return to [Management-level aggregation and retention policy](random-search-management.md#6-maintain-aggregation-and-case-collections) and report separately the number of search attempts, the number of identified bugs, and the number of fixed cases actually registered in CI.

For reproduction in a different process of the published procedure, input hash, new RTL execution, and results of document and tool inspection, refer to [Execution record for 2026-11-03](../../PROVENANCE.md#random-search-20261103).

The checker rejects mismatches explicitly. Its verdict does not depend on Python `assert` statements, which optimization can remove.
