"""Microbenchmark for pygabidulin; emits machine-readable JSON."""

from __future__ import annotations

import argparse
import json
import platform
from statistics import median
from time import perf_counter

import galois
import numpy as np

from gabidulin import GabidulinCode


PARAMETERS = ((4, 2), (6, 2), (8, 4))


def measure(callable_, repeat):
    values = []
    for _ in range(repeat):
        start = perf_counter()
        callable_()
        values.append(perf_counter() - start)
    return 1000 * median(values)


def benchmark_case(n, k, repeat):
    code = GabidulinCode(n, k)
    rng = np.random.default_rng(1000 + n * 10 + k)
    message = galois.GF2(rng.integers(0, 2, size=(n, k)))
    left = galois.GF2(rng.integers(0, 2, size=(n, 1)))
    right = galois.GF2(rng.integers(0, 2, size=(1, n)))
    if not np.any(left):
        left[0, 0] = 1
    if not np.any(right):
        right[0, 0] = 1
    codeword = code.encode(message)
    received = codeword + left @ right

    # Warm up galois/Numba compilation outside the measured region.
    code.encode(message)
    assert code.decode(received).success

    encode_ms = measure(lambda: code.encode(message), repeat)

    def decode():
        result = code.decode(received)
        assert result.success

    decode_ms = measure(decode, repeat)
    return {
        "n": n,
        "k": k,
        "error_rank": 1,
        "encode_ms": encode_ms,
        "decode_ms": decode_ms,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeat", type=int, default=7)
    args = parser.parse_args()
    result = {
        "implementation": "pygabidulin",
        "python": platform.python_version(),
        "platform": platform.platform(),
        "repeat": args.repeat,
        "cases": [benchmark_case(n, k, args.repeat) for n, k in PARAMETERS],
    }
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
