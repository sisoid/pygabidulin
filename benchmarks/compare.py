"""Run comparable pygabidulin and SageMath benchmark scenarios."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def execute(command):
    process = subprocess.run(command, text=True, capture_output=True, check=True)
    return json.loads(process.stdout)


def render(python_result, sage_result=None):
    lines = [
        "| n | k | implementation | encode, ms | decode, ms |",
        "|--:|--:|:--|--:|--:|",
    ]
    by_parameters = {(case["n"], case["k"]): case for case in python_result["cases"]}
    sage_cases = (
        {(case["n"], case["k"]): case for case in sage_result["cases"]}
        if sage_result
        else {}
    )
    for parameters, case in by_parameters.items():
        lines.append(
            f"| {case['n']} | {case['k']} | pygabidulin | "
            f"{case['encode_ms']:.3f} | {case['decode_ms']:.3f} |"
        )
        if parameters in sage_cases:
            other = sage_cases[parameters]
            lines.append(
                f"| {other['n']} | {other['k']} | SageMath Gao | "
                f"{other['encode_ms']:.3f} | {other['decode_ms']:.3f} |"
            )
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeat", type=int, default=7)
    parser.add_argument("--sage", default=shutil.which("sage"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    python_result = execute(
        [sys.executable, str(ROOT / "benchmarks" / "benchmark_python.py"), "--repeat", str(args.repeat)]
    )
    sage_result = None
    if args.sage:
        sage_result = execute(
            [args.sage, "-python", str(ROOT / "benchmarks" / "benchmark_sage.py"), "--repeat", str(args.repeat)]
        )
    table = render(python_result, sage_result)
    note = (
        "\n\nSageMath was not found; install it or pass `--sage` for the comparison."
        if sage_result is None
        else f"\n\nSageMath version: {sage_result['sage']}."
    )
    output = table + note + "\n"
    if args.output:
        args.output.write_text(output)
    print(output, end="")


if __name__ == "__main__":
    main()
