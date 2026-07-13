"""Independent SageMath construction of pygabidulin's systematic code.

Run with ``sage -python validation/sage_reference.py``. A JSON payload is read
from stdin and a JSON result is written to stdout.
"""

from __future__ import annotations

import json
import sys

from sage.all import GF, Matrix, PolynomialRing, vector
from sage.version import version as sage_version


GF2 = GF(2)


def field_from_coefficients(coefficients):
    ring = PolynomialRing(GF2, "x")
    x = ring.gen()
    degree = len(coefficients) - 1
    modulus = sum(GF2(bit) * x ** (degree - i) for i, bit in enumerate(coefficients))
    return GF(2**degree, "a", modulus=modulus)


def from_integer(field, value, degree):
    a = field.gen()
    return sum(field((value >> i) & 1) * a**i for i in range(degree))


def to_integer(value, degree):
    coefficients = value.polynomial().list()
    return sum(int(coefficients[i]) << i for i in range(min(degree, len(coefficients))))


def encode_case(case):
    n, k = case["n"], case["k"]
    field = field_from_coefficients(case["irreducible_poly"])
    points = vector(field, [from_integer(field, 1 << i, n) for i in range(n)])
    check = Matrix(field, n - k, n, lambda i, j: points[j] ** (2**i))

    generator = Matrix(field, k, n)
    generator[:, :k] = Matrix.identity(field, k)
    if n > k:
        parity = check[:, k:].solve_right(check[:, :k])
        generator[:, k:] = parity.transpose()

    message_symbols = vector(
        field,
        [
            from_integer(field, sum(case["message"][i][j] << i for i in range(n)), n)
            for j in range(k)
        ],
    )
    codeword = message_symbols * generator
    syndrome = codeword * check.transpose()

    return {
        "n": n,
        "k": k,
        "generator": [[to_integer(value, n) for value in row] for row in generator.rows()],
        "parity_check": [[to_integer(value, n) for value in row] for row in check.rows()],
        "codeword_symbols": [to_integer(value, n) for value in codeword],
        "syndrome": [to_integer(value, n) for value in syndrome],
    }


def main():
    payload = json.load(sys.stdin)
    result = {
        "sage_version": sage_version,
        "cases": [encode_case(case) for case in payload["cases"]],
    }
    json.dump(result, sys.stdout, sort_keys=True)


if __name__ == "__main__":
    main()
