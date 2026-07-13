"""Microbenchmark for SageMath's public Gabidulin Gao decoder.

Run with ``sage -python benchmarks/benchmark_sage.py``.
"""

from __future__ import annotations

import argparse
import json
from statistics import median
from time import perf_counter

from sage.all import GF, codes, vector
from sage.version import version as sage_version


PARAMETERS = ((4, 2), (6, 2), (8, 4))


def measure(callable_, repeat):
    values = []
    for _ in range(repeat):
        start = perf_counter()
        callable_()
        values.append(perf_counter() - start)
    return 1000 * median(values)


def benchmark_case(n, k, repeat):
    field = GF(2**n, "a")
    a = field.gen()
    evaluation_points = [a**i for i in range(n)]
    code = codes.GabidulinCode(
        field, n, k, GF(2), evaluation_points=evaluation_points
    )
    encoder = code.encoder("VectorEvaluation")
    decoder = code.decoder("Gao")
    message = vector(field, [a ** (2 * i + 1) for i in range(k)])
    error = vector(field, [a if i % 2 == 0 else 0 for i in range(n)])
    codeword = encoder.encode(message)
    received = codeword + error

    encoder.encode(message)
    assert decoder.decode_to_code(received) == codeword
    encode_ms = measure(lambda: encoder.encode(message), repeat)

    def decode():
        assert decoder.decode_to_code(received) == codeword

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
        "implementation": "SageMath GabidulinGaoDecoder",
        "sage": sage_version,
        "repeat": args.repeat,
        "cases": [benchmark_case(n, k, args.repeat) for n, k in PARAMETERS],
    }
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
