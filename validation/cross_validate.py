"""Cross-check systematic matrices and codewords against SageMath."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np

from gabidulin import GabidulinCode, matrix_to_symbols


ROOT = Path(__file__).resolve().parents[1]


def python_payload():
    source = json.loads((ROOT / "validation" / "cases.json").read_text())
    cases = []
    expected = []
    for item in source["cases"]:
        code = GabidulinCode(item["n"], item["k"])
        message = np.asarray(item["message"], dtype=np.uint8)
        word = code.encode(message)
        cases.append(
            {
                **item,
                "irreducible_poly": np.asarray(
                    code.field.irreducible_poly.coeffs, dtype=np.uint8
                ).tolist(),
            }
        )
        expected.append(
            {
                "generator": np.asarray(code.generator_matrix, dtype=np.uint64).tolist(),
                "parity_check": np.asarray(
                    code.parity_check_matrix, dtype=np.uint64
                ).tolist(),
                "codeword_symbols": np.asarray(
                    matrix_to_symbols(word, code.field), dtype=np.uint64
                ).tolist(),
                "syndrome": [0] * (code.n - code.k),
            }
        )
    return {"cases": cases}, expected


def run(sage: str):
    payload, expected = python_payload()
    process = subprocess.run(
        [sage, "-python", str(ROOT / "validation" / "sage_reference.py")],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        check=True,
    )
    actual = json.loads(process.stdout)
    mismatches = []
    for index, (reference, python_result) in enumerate(zip(actual["cases"], expected)):
        for key, value in python_result.items():
            if reference[key] != value:
                mismatches.append(f"case {index}: {key} differs")
    return actual["sage_version"], mismatches, len(expected)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sage", default=shutil.which("sage"))
    args = parser.parse_args()
    if not args.sage:
        parser.error("SageMath is not on PATH; install Sage or pass --sage")
    version, mismatches, case_count = run(args.sage)
    if mismatches:
        print("\n".join(mismatches), file=sys.stderr)
        return 1
    print(f"SageMath {version}: {case_count} cases matched exactly")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
