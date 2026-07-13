git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-n6Imz5Bp' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-YK2zXfdy' (errno=Operation not permitted)
"""Conversions and linear algebra shared by the codec."""

from __future__ import annotations

import galois
import numpy as np

GF2 = galois.GF(2)


def as_binary_matrix(value: object, *, shape: tuple[int, int] | None = None):
    """Return *value* as a matrix over GF(2), validating its shape."""
    array = np.asarray(value)
    if array.ndim != 2:
        raise ValueError("expected a two-dimensional binary matrix")
    if np.any((array != 0) & (array != 1)):
        raise ValueError("binary matrices may only contain 0 and 1")
    result = GF2(array.astype(np.uint8, copy=False))
    if shape is not None and result.shape != shape:
        raise ValueError(f"expected matrix shape {shape}, got {result.shape}")
    return result


def matrix_to_symbols(matrix: object, field=None):
    """Map an ``m x n`` GF(2) matrix to ``n`` symbols in GF(2^m).

    Row 0 is the coefficient of 1, row 1 the coefficient of x, and so on.
    This is the bit order used by the original MATLAB implementation.
    """
    bits = as_binary_matrix(matrix)
    extension_degree = bits.shape[0]
    field = field or galois.GF(2**extension_degree)
    if field.characteristic != 2 or field.degree != extension_degree:
        raise ValueError(
            f"matrix has {extension_degree} rows, but field is {field.name}"
        )
    weights = field(1 << np.arange(extension_degree, dtype=np.uint64))
    return weights @ field(np.asarray(bits, dtype=np.uint8))


def symbols_to_matrix(symbols: object, extension_degree: int | None = None):
    """Expand GF(2^m) symbols into an ``m x n`` polynomial-basis matrix."""
    if not isinstance(symbols, galois.FieldArray):
        raise TypeError("symbols must be a galois.FieldArray")
    if symbols.ndim != 1:
        raise ValueError("symbols must be one-dimensional")
    extension_degree = extension_degree or type(symbols).degree
    if type(symbols).characteristic != 2 or type(symbols).degree != extension_degree:
        raise ValueError("symbols must belong to GF(2^m)")
    integers = np.asarray(symbols, dtype=np.uint64)
    shifts = np.arange(extension_degree, dtype=np.uint64)[:, None]
    return GF2(((integers[None, :] >> shifts) & 1).astype(np.uint8))


def binary_rank(matrix: object) -> int:
    """Compute matrix rank over GF(2)."""
    reduced = as_binary_matrix(matrix).row_reduce()
    return int(np.count_nonzero(np.any(np.asarray(reduced) != 0, axis=1)))


def right_solve(vector, matrix):
    """Solve ``x @ matrix = vector`` for the row vector ``x``."""
    if vector.ndim != 1 or matrix.ndim != 2:
        raise ValueError("right_solve expects a vector and a square matrix")
    return np.linalg.solve(matrix.T, vector)
