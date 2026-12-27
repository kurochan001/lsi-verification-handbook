#!/usr/bin/env python3
"""Report the uvm suite of run_kirimasim_examples.py without deciding a CI run.

Three jobs are known to fail, because kirimasim's coverage file does not name
covergroup bins. A plain FAIL would therefore look the same every day. This
report compares the run with the recorded result, down to the number of passed
checks in the jobs known to fail, and says what differs. Every outcome,
including a missing run, is reported with exit code 0. Only wrong arguments or
an output that cannot be written exit non-zero.
"""
import argparse
import json
from pathlib import Path
import sys

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from kirimasim_results import cell, overview, render as render_campaign  # noqa: E402

ISSUE = "[kirimasim #205](https://github.com/kurochan001/kirimasim/issues/205)"
RECORD_URL = ("https://github.com/kurochan001/lsi-verification-handbook/blob/main/"
              "docs/case-study-kirimasim/results.ja.md#uvmの例")
# Passed and planned checks of the jobs that fail in the recorded run (2026-12-27, kirimasim 0.7.4).
KNOWN_FAILURES = {"local-uvm-coordination": (15, 19), "local-uvm-random": (11, 17),
                  "local-uvm-reg-sequences": (15, 26)}


def passed_checks(out, job):
    """Return (passed, planned) checks of one job, or None if its runner left no usable record."""
    try:
        record = json.loads((out / "campaign/runs" / job / "summary.json").read_text())
        return sum(row["status"] == "pass" for row in record["results"]), record["planned"]
    except (OSError, ValueError, KeyError, TypeError):
        return None


def preflight_errors(out):
    """Return why run_regression.py started no job, or [] if its preflight passed or left no record."""
    try:
        check = json.loads((out / "campaign/preflight.json").read_text())
        return [] if check["success"] else [str(error) for error in check["errors"]] or ["unknown"]
    except (OSError, ValueError, KeyError, TypeError):
        return []


def differences(summary, out):
    """Return (better, worse): lines on what differs from the recorded run."""
    better, worse = [], []
    stopped = preflight_errors(out)
    if stopped:
        # No job started, so a line for each job would only hide the reason.
        return [], ["事前の確認で止まり、1つも実行していません（" + "、".join(f"`{cell(error)}`" for error in stopped) + "）"]
    rows = {row["id"]: row for row in summary["results"]}
    for job, row in sorted(rows.items()):
        abnormal, known = row["native"]["abnormal"], KNOWN_FAILURES.get(job)
        if abnormal:
            worse.append(f"`{cell(job)}`：異常終了が{abnormal}回あります")
        if row["success"]:
            if known:
                better.append(f"`{cell(job)}`：不合格の記録がありましたが、合格しました")
        elif known is None:
            worse.append(f"`{cell(job)}`：合格の記録がありましたが、不合格です（{cell(row.get('message', ''))}）")
        else:
            checks = passed_checks(out, job)
            if checks is None:
                worse.append(f"`{cell(job)}`：判定の記録がありません")
            elif checks != known:
                line = (f"`{cell(job)}`：通過した判定が{checks[0]}／{checks[1]}件です"
                        f"（記録は{known[0]}／{known[1]}件）")
                (better if checks[1] == known[1] and checks[0] > known[0] else worse).append(line)
    if not summary["complete"]:
        worse.append("実行が完了していません")
    if summary["source_changes"]:
        worse.append("実行中に入力が変わりました")
    missing = sorted(set(KNOWN_FAILURES) - set(rows))
    if missing:
        worse.append("結果のないジョブがあります：" + "、".join(f"`{job}`" for job in missing))
    return better, worse


def render(summary, reason, better, worse, commit, examples_base, started=True):
    lines = ["## UVMの例の実行（報告のみ）", "",
             "固定版のUVMライブラリで、UVMの例を実行した結果です。このワークフローの合否には影響しません。", ""]
    if summary is None:
        return "\n".join(lines + [f"結果がありません（{cell(reason)}）。", ""])
    if better or worse:
        lines += [f"**[記録した結果]({RECORD_URL})と違います。**", ""]
        lines += [f"- 悪化または要確認：{line}" for line in worse]
        lines += [f"- 改善：{line}" for line in better]
    else:
        lines += [f"[記録した結果]({RECORD_URL})と同じです。不合格の{len(KNOWN_FAILURES)}ジョブは、"
                  f"covergroupのbinを名前で読めないためです（{ISSUE}）。"]
    if not started:
        return "\n".join(lines + ["", *overview(summary, commit, summary["results"]), ""])
    return "\n".join(lines + ["", render_campaign(summary, commit, examples_base)])


def load(out):
    """Return (summary, None), or (None, why there is no result to report)."""
    try:
        summary = json.loads((out / "summary.json").read_text())
    except OSError:
        return None, "スイートを実行できなかったか、途中で止まりました"
    except ValueError:
        return None, "summary.jsonを読めません"
    if summary.get("suite") != "uvm":
        return None, "uvmスイートの結果ではありません"
    return summary, None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True, help="--out directory of the uvm suite")
    parser.add_argument("--commit", required=True, help="full kirimasim commit that was run")
    parser.add_argument("--examples-base", default="../../examples", help="link prefix of the example directories")
    parser.add_argument("--out", type=Path, required=True, help="write the Markdown report here")
    args = parser.parse_args()
    summary, reason = load(args.run)
    better, worse = differences(summary, args.run) if summary else ([], [])
    text = render(summary, reason, better, worse, args.commit, args.examples_base,
                  started=not preflight_errors(args.run))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text)
    if reason:
        print(f"::warning title=kirimasim UVM suite::{reason}")
    for line in worse:
        print(f"::warning title=kirimasim UVM suite::{line}")
    for line in better:
        print(f"::notice title=kirimasim UVM suite::{line}")
    print("UVM suite:", reason or f"{summary['passed']}/{summary['planned']} jobs passed, "
          f"{len(worse)} worse and {len(better)} better than the record")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
