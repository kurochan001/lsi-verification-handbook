#!/usr/bin/env python3
"""Render a kirimasim campaign summary as Markdown tables.

The same output is the GitHub summary of each run and the recorded table in
both editions of docs/case-study-kirimasim/results.md. Anything short of a
complete, passing campaign is shown as a failure.
"""
import argparse
import json
from pathlib import Path
import re
import sys

COMMIT_URL = "https://github.com/kurochan001/kirimasim/commit/"
MESSAGE_LIMIT = 300


def cell(text):
    """Keep free-form text inside one table cell."""
    flat = " ".join(str(text).split())
    if len(flat) > MESSAGE_LIMIT:
        flat = flat[:MESSAGE_LIMIT - 1] + "…"
    return flat.replace("&", "&amp;").replace("<", "&lt;").replace("|", "\\|")


def exit_counts(codes):
    return "、".join(f"{code}が{count:,}回" for code, count in sorted(codes.items())) or "なし"


def counted(number, noun):
    return f"{number:,} {noun}" if number == 1 else f"{number:,} {noun}s"


def overview(summary, commit, rows, language='ja'):
    passed, planned = summary["passed"], summary["planned"]
    verdict = "PASS" if summary["success"] and summary["complete"] else "FAIL"
    version = f"| kirimasim | [`{commit[:12]}`]({COMMIT_URL}{commit}) |"
    profile, seed, examples = cell(summary['profile']), summary['seed'], summary['selected_examples']
    codes = summary["simulation_returncodes"]
    native, changes = summary["native"], summary["source_changes"]
    if language == 'en':
        exits = ", ".join(f"code {code} × {count:,}" for code, count in sorted(codes.items())) or "none"
        lines = ["| Item | Value |", "| --- | --- |", version,
                 f"| Plan | {profile}, seed {seed}, {counted(examples, 'example')} across {counted(planned, 'configuration')} |",
                 f"| Result | **{passed}/{planned} {verdict}** |"]
        if not summary["complete"]:
            lines.append(f"| Completion | **Incomplete** ({counted(len(rows), 'result')}) |")
        return lines + [f"| Lowering invocations | {native['lowering']:,} |",
                        f"| Simulator invocations | {native['simulations']:,} ({exits}) |",
                        f"| Abnormal terminations | {native['abnormal']:,} |",
                        "| Inputs changed during execution | " + (cell(", ".join(changes)) if changes else "none") + " |"]
    exits = exit_counts(codes)
    lines = ["| 項目 | 値 |", "| --- | --- |", version,
             f"| 計画 | {profile}、seed {seed}、{examples}例・{planned}構成 |",
             f"| 結果 | **{passed}／{planned} {verdict}** |"]
    if not summary["complete"]:
        lines.append(f"| 完了 | **未完了**（結果は{len(rows)}件） |")
    return lines + [f"| lowering | {native['lowering']:,}回 |",
                    f"| シミュレーション | {native['simulations']:,}回（終了コード{exits}） |",
                    f"| 異常終了 | {native['abnormal']:,}回 |",
                    "| 実行中の入力変更 | " + (cell("、".join(changes)) if changes else "なし") + " |"]


def failures(rows, language="ja"):
    failed = [row for row in rows if not row["success"]]
    if not failed:
        return []
    if language == 'en':
        lines = ["", "### Failed configurations", "", "| Configuration | Details |", "| --- | --- |"]
    else:
        lines = ["", "### 不合格の構成", "", "| 構成 | 内容 |", "| --- | --- |"]
    for row in failed:
        abnormal = row["native"]["abnormal"]
        detail = row.get("message", "")
        if abnormal:
            detail += f" ({counted(abnormal, 'abnormal termination')})" if language == 'en' else f"（異常終了{abnormal}回）"
        lines.append(f"| `{cell(row['id'])}` | {cell(detail)} |")
    return lines


def by_example(rows, examples_base, language="ja"):
    groups = {}
    for row in rows:
        groups.setdefault(row.get("example") or row["id"], []).append(row)
    if language == 'en':
        heading, readme, separator, total = 'Results by example', 'README.md', '/', 'Total'
        header = '| Example | Configurations | Result | Lowering invocations | Simulator invocations | Abnormal terminations |'
    else:
        heading, readme, separator, total = '例ごとの結果', 'README.ja.md', '／', '合計'
        header = '| 例 | 構成 | 結果 | lowering | シミュレーション | 異常終了 |'
    lines = ['', '### ' + heading, '', header, '| --- | ---: | --- | ---: | ---: | ---: |']
    for name, group in sorted(groups.items()):
        passed = sum(row["success"] for row in group)
        result = 'PASS'
        if passed != len(group):
            result = f"**FAIL** ({passed}/{len(group)})" if language == 'en' else f"**FAIL**（{passed}／{len(group)}）"
        totals = [sum(row["native"][key] for row in group)
                  for key in ("lowering", "simulations", "abnormal")]
        lines.append(f"| [{cell(name)}]({examples_base}/{name}/{readme}) | {len(group)} | {result} | "
                     + " | ".join(f"{value:,}" for value in totals) + " |")
    totals = [sum(row["native"][key] for row in rows)
              for key in ("lowering", "simulations", "abnormal")]
    lines.append(f"| {total} | {len(rows)} | {sum(row['success'] for row in rows)}{separator}{len(rows)} | "
                 + " | ".join(f"{value:,}" for value in totals) + " |")
    return lines


def render(summary, commit, examples_base, language="ja"):
    if language not in ("en", "ja"):
        raise ValueError(f"unknown report language: {language}")
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError(f"not a full kirimasim commit: {commit!r}")
    rows = summary["results"]
    return "\n".join(overview(summary, commit, rows, language) + failures(rows, language)
                     + by_example(rows, examples_base.rstrip("/"), language)) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--commit", required=True, help="full kirimasim commit that was run")
    parser.add_argument("--examples-base", default="../../examples",
                        help="link prefix of the example directories")
    parser.add_argument("--language", choices=("en", "ja"), default="ja", help="language of the report and example links")
    parser.add_argument("--out", type=Path, help="write here instead of standard output")
    args = parser.parse_args()
    try:
        text = render(json.loads(args.summary.read_text()), args.commit, args.examples_base, args.language)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"KIRIMASIM_RESULTS_ERROR {error!r}", file=sys.stderr)
        return 2
    if args.out:
        args.out.write_text(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
