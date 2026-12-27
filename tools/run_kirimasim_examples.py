#!/usr/bin/env python3
"""Run registered examples through an explicit kirimasim adapter.

The adapter preserves the original runners and their verdicts. The icarus suite
takes the pure-Icarus examples: their .vvp files are JSON recipes, not
executable Icarus images, and SIR is only lowering evidence. The uvm suite takes
the UVM examples, which build with Verilator: there the build saves the SIR and
the "binary" it leaves is a script that checks the saved design and runs it.
"""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shlex
import shutil
import signal
import subprocess
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]
PARAM_TOP = "kirimasim_parameters"
# Each outer watchdog outlives the one inside it, so a timeout is still recorded
# as an event and buffered output is still flushed before the runner kills us.
WATCHDOG_MARGIN = 5
LOWERING_NOTE = "KIRIMASIM_ADAPTER: lowering only; SIR is not a saved simulation image"
SOURCE_RECIPE = "kirimasim-source-recipe-v1"
VERILATED_RECIPE = "kirimasim-verilated-recipe-v1"
# Verilator build options that need nothing passed on, because kirimasim does
# this anyway: it runs delays and waits (--timing), $dumpvars (--trace),
# assertions (--assert) and cover statements (--coverage-user), and warnings do
# not stop it (-Wno-fatal). --binary and --cc --exe --build choose the main.
VERILATOR_FLAGS = ("--binary", "--cc", "--exe", "--build", "--timing", "--trace",
                   "--assert", "--coverage-user", "-Wno-fatal")
# The C++ mains that the UVM runners build. Both run until $finish and return 2
# if the events run out first; the first one writes coverage.dat after $finish.
# Verilator's own --binary main returns 0 either way and, built with
# --coverage-user, writes coverage.dat either way.
HARNESSES = {"examples/local-uvm-random/sim_main.cpp": dict(coverage=True),
             "examples/local-generated-ral/sim_main.cpp": dict(coverage=False)}
# The tools a UVM example may use. make, the C++ compiler and z3 stay what they
# are; iverilog and vvp, like verilator, are kirimasim through the shims.
UVM_TOOLS = {"verilator", "make", "c++", "cc", "iverilog", "vvp", "z3"}
IDENTIFIER = re.compile(r"[A-Za-z_]\w*")
SIR_HEAD = re.compile(rb"sir 1 design\{timePrecision=-?\d+;sources=\[")


def digest(path):
    # Read in blocks: Python 3.10 has no hashlib.file_digest, and the binary is over 1 GB.
    sha = hashlib.sha256()
    with open(path, "rb") as stream:
        while block := stream.read(1 << 20):
            sha.update(block)
    return sha.hexdigest()


def identity(path):
    """Device, inode, size and modification time: cheap enough to check at every tool start."""
    status = os.stat(path)
    return [status.st_dev, status.st_ino, status.st_size, status.st_mtime_ns]


def binary_config(binary):
    """Freeze the private copy of kirimasim and record what each tool start compares.

    A debug build with Z3 is over 1 GB. Hashing it at each of the thousands of
    tool starts cost about half a second each, so the full SHA-256 is taken once
    here and again by binary_changed() when the campaign ends; a tool start
    compares the identity only. Replacing or rewriting the read-only copy
    changes its inode, size or modification time.
    """
    Path(binary).chmod(0o555)
    return dict(binary=str(binary), binary_sha256=digest(binary), binary_identity=identity(binary))


def check_binary(config):
    if identity(config["binary"]) != config["binary_identity"]:
        raise ValueError("kirimasim binary changed")


def binary_changed(config):
    """The full check when the campaign ends, which also catches what an identity cannot."""
    return identity(config["binary"]) != config["binary_identity"] or digest(config["binary"]) != config["binary_sha256"]


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2) + "\n")


def parse_compile(argv):
    """Accept only the exact Icarus CLI subset used by these example runners."""
    top = output = None
    generation = False
    parameters = {}
    sources = []
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "-g2012":
            generation = True
        elif arg in ("-s", "-o"):
            i += 1
            if i == len(argv):
                raise ValueError("missing argument for " + arg)
            if arg == "-s":
                if top is not None:
                    raise ValueError("multiple top selections")
                top = argv[i]
            else:
                if output is not None:
                    raise ValueError("multiple output selections")
                output = Path(argv[i]).absolute()
        elif arg.startswith("-P"):
            match = re.fullmatch(r"-P([A-Za-z_]\w*)\.([A-Za-z_]\w*)=(-?\d+)", arg)
            if not match:
                raise ValueError("only decimal top-level parameter overrides are supported: " + arg)
            key = match.group(1, 2)
            if key in parameters:
                raise ValueError("duplicate parameter override")
            parameters[key] = match[3]
        elif arg.startswith(("-", "+")):
            raise ValueError("unsupported compiler option: " + arg)
        else:
            path = Path(arg).absolute()
            if path.suffix not in (".sv", ".v") or not path.is_file():
                raise ValueError("missing/non-Verilog source: " + arg)
            if path in sources:
                raise ValueError("duplicate source: " + arg)
            sources.append(path)
        i += 1
    if (not generation or not top or not re.fullmatch(r"[A-Za-z_]\w*", top) or top == PARAM_TOP or
            output is None or not sources):
        raise ValueError("-g2012, one top, output and Verilog sources are required")
    if any(name != top for name, _ in parameters):
        raise ValueError("only parameters of the selected top can be overridden")
    return top, output, parameters, sources


def parameter_source(parameters):
    # A second, inert root preserves the original testbench hierarchy, including
    # $dumpvars(0, original_top). Repeated --top selects exactly these two roots.
    return "`timescale 1ns/1ps\nmodule " + PARAM_TOP + ";\n" + "".join(
        f"  defparam {top}.{name} = {value};\n"
        for (top, name), value in parameters.items()) + "endmodule\n"


def source_command(binary, top, sources, overrides, timeout):
    # --max-wall-time takes whole seconds; round up so the limit is never shortened.
    return [binary, "--top=" + top, "--top=" + PARAM_TOP, "--timescale=1ns/1ps",
            "--seed=0", "--stop=error", "--max-wall-time=" + str(math.ceil(timeout)),
            *map(str, sources), str(overrides)]


def native(command, phase, recipe, config, note=LOWERING_NOTE, finish=None):
    """Start kirimasim once and record the start as an event.

    finish(event, code), when given, runs after a start that ended by itself. It
    may add to the event and returns the exit code to report; if it fails, the
    event records the error and the code is 2. The event keeps the reported code,
    which the audit reads, and kirimasim's own code when that differs.
    """
    event = dict(phase=phase, recipe=str(recipe), cwd=str(Path.cwd()), command=command,
                 adapter_sha256=digest(__file__), returncode=None, error=None)
    try:
        result = subprocess.run(command, capture_output=True,
                                timeout=math.ceil(config["timeout"]) + WATCHDOG_MARGIN)
        event["returncode"] = result.returncode
        stdout, stderr = result.stdout, result.stderr
    except subprocess.TimeoutExpired as exc:
        event.update(returncode=124, error="host timeout")
        stdout, stderr = exc.stdout or b"", (exc.stderr or b"") + b"\nKIRIMASIM_ADAPTER host timeout\n"
    except OSError as exc:
        event.update(returncode=127, error=str(exc))
        stdout, stderr = b"", str(exc).encode()
    code = event["returncode"]
    code = code if code >= 0 else 128 - code
    if finish is not None and event["error"] is None:
        own = code
        try:
            code = finish(event, code)
        except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
            event["error"] = "adapter: " + str(exc)
            stderr += ("\nKIRIMASIM_ADAPTER_ERROR: " + str(exc) + "\n").encode()
            code = 2
        if code != own:
            event.update(returncode=code, kirimasim_returncode=event["returncode"])
    diagnostic = stderr.decode(errors="replace")
    event["unsupported"] = re.findall(r"error: unsupported: ([^\n]+)", diagnostic)
    event["diagnostic"] = diagnostic[-6000:]
    write(Path(config["events"]) / (uuid.uuid4().hex + ".json"), event)
    if phase == "lower":
        recipe.with_suffix(".sir").write_bytes(stdout)
        print(note, flush=True)
    else:
        sys.stdout.buffer.write(stdout)
        sys.stdout.buffer.flush()
    sys.stderr.buffer.write(stderr)
    sys.stderr.buffer.flush()
    return code


def verify_recipe(recipe, config, kind=SOURCE_RECIPE):
    data = json.loads(Path(recipe).read_text())
    if data.get("format") != kind:
        raise ValueError("not a " + kind + " recipe")
    if data["binary_sha256"] != config["binary_sha256"]:
        raise ValueError("kirimasim binary changed")
    check_binary(config)
    for name, expected in data["source_sha256"].items():
        if digest(name) != expected:
            raise ValueError("source changed after lowering: " + name)
    return data


def parse_verilator(argv):
    """Accept only the Verilator builds of the UVM example runners.

    VERILATOR_FLAGS lists the options that need nothing passed on. A C++ main is
    accepted only if it is one of HARNESSES, whose behaviour run_verilated()
    reproduces. Without --timescale, files without `timescale get 1ps/1ps, as
    they do in Verilator.
    """
    top = mdir = timescale = harness = None
    flags = set()
    includes, defines, sources = [], [], []
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg in ("--top-module", "--Mdir", "-j", "--timescale"):
            i += 1
            if i == len(argv):
                raise ValueError("missing argument for " + arg)
            value = argv[i]
            if arg == "-j":
                if not value.isdigit():
                    raise ValueError("-j takes a count")
            elif arg == "--top-module":
                if top is not None:
                    raise ValueError("multiple top selections")
                top = value
            elif arg == "--Mdir":
                if mdir is not None:
                    raise ValueError("multiple output directories")
                mdir = Path(value).absolute()
            else:
                if timescale is not None or not re.fullmatch(r"(1|10|100)(s|ms|us|ns|ps|fs)/(1|10|100)(s|ms|us|ns|ps|fs)", value):
                    raise ValueError("one timescale such as 1ns/1ps is accepted: " + value)
                timescale = value
        elif arg in VERILATOR_FLAGS:
            if arg in flags:
                raise ValueError("duplicate option: " + arg)
            flags.add(arg)
        elif arg.startswith("-I"):
            if not arg[2:] or not Path(arg[2:]).is_dir():
                raise ValueError("missing include directory: " + arg)
            includes.append("-I" + str(Path(arg[2:]).absolute()))
        elif arg.startswith("+define+"):
            if not re.fullmatch(r"\+define\+[A-Za-z_]\w*(=[\w.]*)?", arg):
                raise ValueError("unsupported define: " + arg)
            defines.append(arg)
        elif arg.startswith(("-", "+")):
            raise ValueError("unsupported Verilator option: " + arg)
        else:
            path = Path(arg).absolute()
            if path.suffix == ".cpp":
                real = path.resolve()
                name = str(real.relative_to(ROOT)) if real.is_relative_to(ROOT) else None
                if name not in HARNESSES or harness is not None:
                    raise ValueError("not a known C++ harness: " + arg)
                harness = name
            elif path.suffix in (".sv", ".v") and path.is_file():
                if path in sources:
                    raise ValueError("duplicate source: " + arg)
                sources.append(path)
            else:
                raise ValueError("missing/non-Verilog source: " + arg)
        i += 1
    harnessed = {"--cc", "--exe", "--build"}
    if not ("--binary" in flags and not flags & harnessed and harness is None or
            "--binary" not in flags and harnessed <= flags and harness is not None):
        raise ValueError("give --binary, or --cc --exe --build with a known C++ harness")
    if not top or not re.fullmatch(r"[A-Za-z_]\w*", top) or mdir is None or not sources:
        raise ValueError("one top, --Mdir and Verilog sources are required")
    coverage = HARNESSES[harness]["coverage"] if harness else "--coverage-user" in flags
    return dict(top=top, mdir=mdir, timescale=timescale or "1ps/1ps", includes=includes,
                defines=defines, sources=sources, harness=harness, coverage=coverage)


def build_verilated(argv, config):
    """Lower the sources and leave a V<top> that runs the saved SIR, as Verilator leaves a binary."""
    check_binary(config)
    spec = parse_verilator(argv)
    spec["mdir"].mkdir(parents=True, exist_ok=True)
    executable = spec["mdir"] / ("V" + spec["top"])
    recipe = spec["mdir"] / ("V" + spec["top"] + ".kirimasim.json")
    sir = recipe.with_suffix(".sir")
    for path in (executable, recipe, sir):
        if path.exists():
            path.unlink()
    command = [config["binary"], "--top=" + spec["top"], "--timescale=" + spec["timescale"],
               *spec["includes"], *spec["defines"], *map(str, spec["sources"])]
    code = native([*command, "--dump-sir=1"], "lower", recipe, config,
                  note="KIRIMASIM_ADAPTER: SIR saved; V" + spec["top"] + " runs it")
    if code != 0:
        return code
    if not sir.stat().st_size:
        raise ValueError("empty lowered SIR")
    inputs = [*spec["sources"], sir] + ([ROOT / spec["harness"]] if spec["harness"] else [])
    write(recipe, dict(format=VERILATED_RECIPE, binary_sha256=config["binary_sha256"],
                       command=[config["binary"], "--load-sir=" + str(sir), "--seed=0", "--stop=error",
                                "--max-wall-time=" + str(math.ceil(config["timeout"]))],
                       harness=spec["harness"], coverage=spec["coverage"], sir=str(sir), cwd=str(Path.cwd()),
                       source_sha256={str(p): digest(p) for p in inputs}))
    write_shim(executable, "verilated", arguments=[recipe])
    return 0


def sir_string(data, i):
    """Decode the quoted string at data[i]; None if data ends inside it."""
    out = bytearray()
    i += 1
    while i < len(data):
        byte = data[i]
        if byte == 0x22:
            return out.decode("utf-8", "surrogateescape"), i + 1
        if byte != 0x5C:
            out.append(byte)
            i += 1
        elif i + 1 < len(data) and data[i + 1] in (0x22, 0x5C):
            out.append(data[i + 1])
            i += 2
        elif i + 3 <= len(data):
            if not re.fullmatch(rb"[0-9a-f]{2}", data[i + 1:i + 3]):
                raise ValueError("bad escape in SIR string")
            out.append(int(data[i + 1:i + 3], 16))
            i += 3
        else:
            return None
    return None


def sir_sources(path):
    """The source-name table at the head of a canonical format-1 SIR file."""
    data = b""
    with open(path, "rb") as stream:
        while True:
            chunk = stream.read(1 << 20)
            data += chunk
            head = SIR_HEAD.match(data)
            if head is None and len(data) > 256:
                raise ValueError("not a canonical format-1 SIR file")
            if head is not None:
                names, i = [], head.end()
                while i < len(data):
                    if data[i] == 0x5D and not names:
                        return names
                    if data[i] != 0x22:
                        raise ValueError("malformed SIR source table")
                    parsed = sir_string(data, i)
                    if parsed is None:
                        break
                    names.append(parsed[0])
                    i = parsed[1]
                    if i < len(data) and data[i] == 0x5D:
                        return names
                    if i < len(data):
                        if data[i] != 0x2C:
                            raise ValueError("malformed SIR source table")
                        i += 1
            if not chunk:
                raise ValueError("SIR ends inside its source table")


def verilator_bin(row, types):
    """Return (covergroup, bin, crossed bins) as Verilator 5.052 names them, or None if it may differ.

    The names were compared with coverage files that the pinned Verilator wrote:
    single bins of a labelled coverpoint, and automatic bins of a cross of such
    bins, in a covergroup that a class declares. Verilator numbers the elements
    of arrays and the automatic bins of a coverpoint in its own way and marks
    default bins, so these are not translated. kirimasim gives names since
    160be534c875; without a name there is nothing to translate.
    """
    name, label = row.get("name"), row.get("label")
    if name is None:
        return None
    scope, _, group = types[tuple(row["instance"])].rpartition("::")
    if not scope or not IDENTIFIER.fullmatch(group) or not IDENTIFIER.fullmatch(label):
        return None
    if row["kind"] == "coverpoint-bin" and IDENTIFIER.fullmatch(name):
        return "__vlAnonCG_" + group, name, None
    if row["kind"] == "cross-bin" and name[:1] == "<" and name[-1:] == ">":
        crossed = name[1:-1].split(",")
        if len(crossed) > 1 and all(map(IDENTIFIER.fullmatch, crossed)):
            return "__vlAnonCG_" + group, "_x_".join(crossed), ",".join(crossed)
    return None


def verilator_coverage(path, sir, cwd):
    """Write a kirimasim coverage file as Verilator coverage records.

    Each cover property gets its label, file, line and nonvacuous successes.
    A covergroup bin gets its name if verilator_bin() can give the one Verilator
    writes, and the hits of all instances together, as Verilator sums them. Its
    line and column are those of the coverpoint or cross, because the file does
    not give those of the bin. A comment line counts the bins left out.
    """
    data = json.loads(Path(path).read_text())
    if not isinstance(data, dict) or data.get("schema") != "kirimasim.coverage/1":
        raise ValueError("unexpected coverage schema")
    sources = sir_sources(sir)

    def position(row, count):
        """The file, line and column of a row whose count is valid."""
        index, line, column = row["source"]
        if any(type(v) is not int or v < 0 for v in (index, line, column, count)) or index >= len(sources):
            raise ValueError("malformed coverage row")
        return dict(f=str((Path(cwd) / sources[index]).resolve()), l=str(line), n=str(column))

    def record(fields, count):
        if any(c in value for value in fields.values() for c in "'\x01\x02\n"):
            raise ValueError("a name cannot be written as a Verilator coverage record")
        return "C '" + "".join("\x01" + k + "\x02" + v for k, v in fields.items()) + "' " + str(count)

    lines, bins, left_out = [], {}, 0
    for row in data["directives"]:
        if row["kind"] != "cover-property":
            raise ValueError("a " + str(row["kind"]) + " row has no Verilator coverage record")
        if type(row["vacuous"]) is not int or not isinstance(row["name"], str):
            raise ValueError("malformed coverage row")
        if row["vacuous"]:
            raise ValueError("vacuous successes of " + row["name"] + " have no Verilator coverage record")
        lines.append(record(dict(t="user", **position(row, row["successes"]), o=row["name"].rsplit(".", 1)[-1],
                                 h="TOP." + row["name"]), row["successes"]))
    types = {tuple(row["id"]): row["type"] for row in data.get("instances", [])}
    for row in data["points"]:
        names = verilator_bin(row, types)
        if names is None:
            left_out += 1
            continue
        group, name, crossed = names
        cross = dict(cross="1", Cb=crossed) if crossed else {}
        fields = dict(t="covergroup", page="v_covergroup/" + group, **position(row, row["hits"]), bin=name, **cross,
                      h=".".join((group, row["label"], name)))
        key = tuple(fields.items())
        bins[key] = bins.get(key, 0) + row["hits"]
    lines += [record(dict(key), hits) for key, hits in bins.items()]
    head = ["# SystemC::Coverage-3",
            "# Written by the kirimasim adapter from " + Path(path).name + ": cover properties and covergroup bins; "
            f"{left_out} bins are left out because that file does not give the name Verilator would write"]
    return "\n".join(head + lines) + "\n", dict(cover_properties=len(data["directives"]), bins=len(bins),
                                                 bins_left_out=left_out)


def verilated_code(harnessed, code, end_reason):
    """What V<top> returns for kirimasim's exit code and the end reason in its result.

    Exit code 0 needs a result that ended by $finish or because the events ran
    out; anything else is an adapter error. Verilator's --binary main returns 0
    either way, a known C++ harness 2 when the events ran out first.
    """
    if code != 0:
        return code
    if end_reason not in ("finish", "quiescent"):
        raise ValueError("kirimasim exited with 0 without a result that ended by $finish or quiescence")
    return 2 if harnessed and end_reason == "quiescent" else 0


def run_verilated(argv, config):
    if not argv or any(not arg.startswith("+") for arg in argv[1:]):
        raise ValueError("a verilated run takes its recipe followed by plusargs")
    recipe = Path(argv[0]).absolute()
    data = verify_recipe(recipe, config, VERILATED_RECIPE)
    cwd = Path.cwd()
    result, coverage, records = cwd / "kirimasim-result.json", cwd / "kirimasim-coverage.json", cwd / "coverage.dat"
    # Like the Verilator build, leave no coverage.dat from an earlier run behind.
    for path in (result, coverage, *([records] if data["coverage"] else [])):
        if path.exists():
            path.unlink()
    command = [*data["command"], "--result=" + str(result)]
    if data["coverage"]:
        command.append("--coverage=" + str(coverage))

    def finish(event, code):
        event["harness"] = data["harness"]
        event["end_reason"] = json.loads(result.read_text())["end"]["reason"] if result.is_file() else None
        reported = verilated_code(data["harness"] is not None, code, event["end_reason"])
        if reported != code:
            print("KIRIMASIM_ADAPTER: events ran out before $finish; the harness returns 2", file=sys.stderr)
        elif code == 0 and data["coverage"]:
            text, event["coverage"] = verilator_coverage(coverage, data["sir"], data["cwd"])
            records.write_text(text)
        return reported
    return native([*command, *argv[1:]], "run", recipe, config, finish=finish)


def adapter(mode, argv):
    config = json.loads(Path(os.environ["KIRIMASIM_ADAPTER_CONFIG"]).read_text())
    if argv == (["--version"] if mode == "verilator" else ["-V"]):
        print("kirimasim adapter (" + mode + " interface; not " +
              ("Verilator" if mode == "verilator" else "Icarus Verilog") + ")")
        print(config["version"])
        return 0
    if mode == "verilator":
        return build_verilated(argv, config)
    if mode == "verilated":
        return run_verilated(argv, config)
    if mode == "compile":
        check_binary(config)
        top, output, parameters, sources = parse_compile(argv)
        if output.exists():
            output.unlink()
        overrides = output.with_suffix(".parameters.sv")
        overrides.write_text(parameter_source(parameters))
        command = source_command(config["binary"], top, sources, overrides, config["timeout"])
        data = dict(format="kirimasim-source-recipe-v1", command=command,
                    binary_sha256=config["binary_sha256"],
                    source_sha256={str(p): digest(p) for p in [*sources, overrides]})
        code = native([*command, "--dump-sir"], "lower", output, config)
        if code == 0:
            if not output.with_suffix(".sir").stat().st_size:
                raise ValueError("empty lowered SIR")
            write(output, data)
        return code
    if not argv or any(not arg.startswith("+") for arg in argv[1:]):
        raise ValueError("run requires a source recipe followed by plusargs")
    recipe = Path(argv[0]).absolute()
    data = verify_recipe(recipe, config)
    return native([*data["command"], *argv[1:]], "run", recipe, config)


def eligible(entry, suite):
    """The icarus suite takes pure-Icarus simulations, the uvm suite the UVM examples built with Verilator."""
    if entry["kind"] != "simulation":
        return False
    tools = set(entry["tools"])
    if suite == "icarus":
        return tools == {"iverilog", "vvp"}
    return "uvm-home" in entry.get("options", []) and "verilator" in tools and tools <= UVM_TOOLS


def selected_entries(registry, names, suite="icarus"):
    examples = {e["id"] for e in registry["examples"] if eligible(e, suite)}
    if names and set(names) - examples:
        raise ValueError("only registered simulation examples of the " + suite + " suite can be selected")
    return sorted(set(names or examples))


def audit_events(events):
    lower = [e for e in events if e["phase"] == "lower"]
    runs = [e for e in events if e["phase"] == "run"]
    bad = [e for e in events if e.get("error") or e.get("unsupported") or
           e["returncode"] not in ((0,) if e["phase"] == "lower" else (0, 1))]
    return dict(success=bool(lower and runs) and not bad, lowering=len(lower),
                simulations=len(runs), abnormal=len(bad))


def returncode_counts(events, phase=None):
    """Count exit codes of all tool starts, or of one phase such as "run"."""
    return dict(Counter(str(e["returncode"]) for e in events if phase in (None, e["phase"])))


def snapshot_inputs():
    return sorted(p for base in ("examples", "tools")
                  for p in (ROOT / base).rglob("*")
                  if p.is_file() and not any(x in p.parts for x in
                  ("node_modules", "__pycache__")) and p.suffix in
                  (".py", ".sv", ".svh", ".v", ".cpp", ".json", ".hex", ".txt"))


def write_shim(path, mode, python=sys.executable, arguments=()):
    # A shebang cannot hold an interpreter path with spaces, so go through sh.
    command = [python, str(Path(__file__).resolve()), "--adapter-" + mode, *map(str, arguments)]
    Path(path).write_text("#!/bin/sh\nexec " + shlex.join(command) + ' "$@"\n')
    Path(path).chmod(0o755)


def selection_plan(registry, names=None, suite="icarus"):
    """Selected examples and the number of jobs their configuration matrices expand to."""
    selected = selected_entries(registry, names, suite)
    entries = {e["id"]: e for e in registry["examples"]}
    jobs = sum(math.prod(len(values) for values in (entries[name].get("matrix") or {}).values()) for name in selected)
    return dict(examples=selected, selected_examples=len(selected), planned=jobs)


def run(a):
    registry = json.loads((ROOT / "tools/regressions.json").read_text())
    selected = selected_entries(registry, a.example, a.suite)
    a.out.mkdir(parents=True, exist_ok=False)
    binary = a.out / "bin/kirimasim"
    binary.parent.mkdir()
    shutil.copy2(a.kirimasim, binary)
    events = a.out / "events"
    events.mkdir()
    version = subprocess.check_output([binary, "--version"], text=True, timeout=30).strip()
    inputs = snapshot_inputs()
    hashes = {str(p.relative_to(ROOT)): digest(p) for p in inputs}
    config = dict(binary_config(binary), version=version, events=str(events), timeout=a.command_timeout)
    write(a.out / "adapter.json", config)
    env = dict(os.environ, KIRIMASIM_ADAPTER_CONFIG=str(a.out / "adapter.json"))
    for name, mode in (("iverilog", "compile"), ("vvp", "run"), ("verilator", "verilator")):
        write_shim(binary.parent / name, mode)
    command = [sys.executable, str(ROOT / "tools/run_regression.py"),
               "--suite", "simulation", "--profile", a.profile, "--seed", str(a.seed),
               "--jobs", str(a.jobs), "--job-timeout", str(a.job_timeout),
               "--command-timeout", str(a.command_timeout + 2 * WATCHDOG_MARGIN),
               "--child-timeout", str(a.job_timeout),
               "--tool-bin", str(binary.parent), "--out", str(a.out / "campaign")]
    if a.suite == "uvm":
        # run_regression checks the library against the pinned source inventory.
        command += ["--uvm-home", str(a.uvm_home)]
    if a.rdl_python is not None:
        command += ["--rdl-python", str(a.rdl_python)]
    for name in selected:
        command += ["--example", name]
    write(a.out / "manifest.json", dict(created_at=datetime.now(timezone.utc).isoformat(), suite=a.suite,
          command=command, selected=selected, source_sha256=hashes, tool=config))
    # Let the regression runner stop its job sessions and save its summary first.
    process = subprocess.Popen(command, env=env)
    previous = {number: signal.signal(number, lambda signum, _frame: process.send_signal(signum))
                for number in (signal.SIGINT, signal.SIGTERM)}
    try:
        returncode = process.wait()
    finally:
        for number, handler in previous.items():
            signal.signal(number, handler)
    summary = json.loads((a.out / "campaign/summary.json").read_text())
    recorded = [json.loads(p.read_text()) for p in sorted(events.glob("*.json"))]
    rows = []
    for row in summary["results"]:
        job = (a.out / "campaign/runs" / row["id"]).resolve()
        own = [e for e in recorded if Path(e["cwd"]).is_relative_to(job)]
        audit = audit_events(own)
        rows.append(dict(id=row["id"], example=row.get("example"),
                         success=row["success"] and audit["success"],
                         runner_success=row["success"], native=audit, message=row["message"]))
    changed = [name for name, value in hashes.items() if not (ROOT / name).is_file() or digest(ROOT / name) != value]
    if snapshot_inputs() != inputs:
        changed.append("source inventory")
    if binary_changed(config):
        changed.append("kirimasim binary")
    complete = summary.get("complete") is True and len(rows) == summary["planned"]
    # The overall audit also covers events whose cwd belongs to no planned job.
    native_audit = audit_events(recorded)
    success = (complete and not changed and returncode == 0 and native_audit["success"] and
               all(r["success"] for r in rows))
    report = dict(success=success, complete=complete, suite=a.suite, profile=a.profile, seed=a.seed,
                  selected_examples=len(selected), planned=summary["planned"],
                  passed=sum(r["success"] for r in rows), source_changes=changed,
                  native=native_audit, results=rows,
                  returncodes=returncode_counts(recorded),
                  simulation_returncodes=returncode_counts(recorded, "run"))
    write(a.out / "summary.json", report)
    print("Kirimasim:", report["passed"], "/", report["planned"], "jobs passed; artifacts:", a.out)
    return 0 if success else 1


def main():
    try:
        if len(sys.argv) > 1 and sys.argv[1] in ("--adapter-compile", "--adapter-run",
                                                  "--adapter-verilator", "--adapter-verilated"):
            return adapter(sys.argv[1].removeprefix("--adapter-"), sys.argv[2:])
        p = argparse.ArgumentParser(description=__doc__)
        p.add_argument("--list", action="store_true", help="print the selected examples and the number of jobs, run nothing")
        p.add_argument("--kirimasim", type=Path)
        p.add_argument("--out", type=Path)
        p.add_argument("--suite", choices=("icarus", "uvm"), default="icarus",
                       help="icarus: pure-Icarus examples; uvm: UVM examples built with Verilator")
        p.add_argument("--uvm-home", type=Path, help="the pinned UVM library, required by the uvm suite")
        p.add_argument("--rdl-python", type=Path, help="passed on to run_regression.py")
        p.add_argument("--example", action="append")
        p.add_argument("--profile", choices=("smoke", "nightly"), default="smoke")
        p.add_argument("--seed", type=int, default=17)
        p.add_argument("--jobs", type=int, default=2)
        p.add_argument("--command-timeout", type=float, default=60)
        p.add_argument("--job-timeout", type=float, default=900)
        a = p.parse_args()
        if a.list:
            registry = json.loads((ROOT / "tools/regressions.json").read_text())
            print(json.dumps(selection_plan(registry, a.example, a.suite), indent=2))
            return 0
        if a.kirimasim is None or a.out is None:
            p.error("--kirimasim and --out are required unless --list is given")
        a.out = a.out.resolve()
        a.kirimasim = a.kirimasim.resolve()
        if a.out.exists() or not a.kirimasim.is_file() or not 1 <= a.jobs <= 16 or not 0 <= a.seed <= 2**31 - 4 or any(
                not math.isfinite(x) or x <= 0 for x in (a.command_timeout, a.job_timeout)):
            p.error("existing kirimasim, fresh --out, jobs 1..16, valid seed and finite positive timeouts required")
        if (a.suite == "uvm") != (a.uvm_home is not None) or a.uvm_home and not (a.uvm_home / "src/uvm_pkg.sv").is_file():
            p.error("the uvm suite, and only it, takes --uvm-home with src/uvm_pkg.sv")
        if a.uvm_home is not None:
            a.uvm_home = a.uvm_home.resolve()
        return run(a)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError) as exc:
        print("KIRIMASIM_ADAPTER_ERROR:", exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
