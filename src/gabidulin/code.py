git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-5OpPpszR' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-UqjD5NrB' (errno=Operation not permitted)
"""Systematic binary Gabidulin codec."""

from __future__ import annotations

from dataclasses import dataclass

import galois
import numpy as np

from .exceptions import DecodingFailure
from .fields import (
    GF2,
    as_binary_matrix,
    binary_rank,
    matrix_to_symbols,
    right_solve,
    symbols_to_matrix,
)
from .polynomials import independent_roots


@dataclass(frozen=True)
class DecodingResult:
    """Outcome of a decoding attempt."""

    codeword: object
    message: object | None
    success: bool
    correction_rank: int
    reason: str | None = None

    def require_success(self):
        """Return the codeword or raise :class:`DecodingFailure`."""
        if not self.success:
            raise DecodingFailure(self.reason or "decoding failed")
        return self.codeword


class GabidulinCode:
    """A systematic ``[n, k, n-k+1]`` Gabidulin code over GF(2^n).

    Messages are ``n x k`` binary matrices and codewords are ``n x n`` binary
    matrices. This is the public matrix interface of the original MATLAB codec.
    """

    def __init__(self, n: int, k: int):
        if not isinstance(n, int) or not isinstance(k, int):
            raise TypeError("n and k must be integers")
        if not 1 <= k <= n:
            raise ValueError("parameters must satisfy 1 <= k <= n")
        self.n = n
        self.k = k
        self.minimum_distance = n - k + 1
        self.field = galois.GF(2**n)
        self.evaluation_points = self.field(1 << np.arange(n, dtype=np.uint64))
        self.parity_check_matrix = self._make_parity_check_matrix()
        self.generator_matrix = self._make_generator_matrix()

    @property
    def decoding_radius(self) -> int:
        return (self.minimum_distance - 1) // 2

    def _make_parity_check_matrix(self):
        rows = self.n - self.k
        check = self.field.Zeros((rows, self.n))
        if rows:
            check[0, :] = self.evaluation_points
            for i in range(1, rows):
                check[i, :] = check[i - 1, :] ** 2
        return check

    def _make_generator_matrix(self):
        generator = self.field.Zeros((self.k, self.n))
        generator[:, : self.k] = self.field.Identity(self.k)
        parity_columns = self.parity_check_matrix[:, self.k :]
        information_columns = self.parity_check_matrix[:, : self.k]
        if parity_columns.size:
            generator[:, self.k :] = np.linalg.solve(
                parity_columns, information_columns
            ).T
        return generator

    def encode_symbols(self, message):
        """Encode a length-``k`` vector over GF(2^n)."""
        message = self.field(message)
        if message.shape != (self.k,):
            raise ValueError(f"expected {self.k} message symbols")
        return message @ self.generator_matrix

    def encode(self, message):
        """Encode an ``n x k`` binary message into an ``n x n`` codeword."""
        message = as_binary_matrix(message, shape=(self.n, self.k))
        symbols = matrix_to_symbols(message, self.field)
        return symbols_to_matrix(self.encode_symbols(symbols), self.n)

    def syndrome(self, word):
        """Return the syndrome of an ``n x n`` binary word."""
        word = as_binary_matrix(word, shape=(self.n, self.n))
        symbols = matrix_to_symbols(word, self.field)
        return symbols @ self.parity_check_matrix.T

    def is_codeword(self, word) -> bool:
        return bool(np.all(self.syndrome(word) == 0))

    def decode(
        self,
        received,
        *,
        row_erasures=None,
        column_erasures=None,
    ) -> DecodingResult:
        """Decode rank errors and known row/column erasure spaces.

        ``row_erasures`` is an ``n x v`` basis for the known column space of
        row erasures. ``column_erasures`` is an ``l x n`` basis for the known
        row space of column erasures. Guaranteed decoding requires
        ``2*t + v + l <= n-k``.
        """
        original = as_binary_matrix(received, shape=(self.n, self.n))
        word = original.copy()
        row_erasures = self._optional_matrix(row_erasures, (self.n, None))
        column_erasures = self._optional_matrix(column_erasures, (None, self.n))
        row_rank = row_erasures.shape[1]
        column_rank = column_erasures.shape[0]
        redundancy = self.n - self.k

        if row_rank + column_rank > redundancy:
            return self._failure(original, "too many erasures for this code")
        if binary_rank(row_erasures) != row_rank:
            return self._failure(original, "row-erasure basis is not full rank")
        if binary_rank(column_erasures) != column_rank:
            return self._failure(original, "column-erasure basis is not full rank")

        syndrome = self.syndrome(word)
        gamma = None
        gamma_matrix = None
        small_g = None
        if column_rank:
            g = matrix_to_symbols(column_erasures.T, self.field)
            small_g = self.field.Zeros((column_rank, column_rank))
            for i in range(column_rank):
                small_g[i, :] = g ** (2**i)
            gamma = right_solve(small_g[0, :] ** (2**column_rank), small_g)
            gamma = self.field(np.concatenate([gamma, self.field([1])]))
            gamma_matrix = self._coefficient_matrix(
                gamma, redundancy, redundancy - column_rank
            )
            syndrome = syndrome @ gamma_matrix

        lambda_coefficients = None
        lambda_matrix = None
        small_a = None
        if row_rank:
            syndrome = self._reverse_frobenius(syndrome)
            a = matrix_to_symbols(row_erasures, self.field)
            a = a ** (2 ** (self.n - (redundancy - column_rank) + 1))
            small_a = self.field.Zeros((row_rank, row_rank))
            for i in range(row_rank):
                small_a[i, :] = a ** (2**i)
            lambda_coefficients = right_solve(small_a[0, :] ** (2**row_rank), small_a)
            lambda_coefficients = self.field(
                np.concatenate([lambda_coefficients, self.field([1])])
            )
            lambda_matrix = self._coefficient_matrix(
                lambda_coefficients,
                redundancy - column_rank,
                redundancy - column_rank - row_rank,
            )
            syndrome = syndrome @ lambda_matrix

        if np.any(syndrome != 0):
            capacity = (redundancy - column_rank - row_rank) // 2
            decoded = self._decode_unknown_error(
                word,
                syndrome,
                capacity,
                column_rank=column_rank,
                row_rank=row_rank,
                gamma=gamma,
                lambda_coefficients=lambda_coefficients,
            )
            if decoded is None:
                return self._failure(original, "unknown rank error is not decodable")
            word = decoded

        if row_rank:
            syndrome = self.syndrome(word)
            if column_rank:
                syndrome = syndrome @ gamma_matrix
            syndrome = self._reverse_frobenius(syndrome)
            theta = right_solve(syndrome[:row_rank], small_a.T)
            if column_rank:
                for i in range(row_rank):
                    roots = independent_roots(gamma[:column_rank], theta[i])
                    if roots.size == 0:
                        return self._failure(original, "cannot resolve row erasure")
                    theta[i] = roots[0]
            erasure_values = symbols_to_matrix(theta, self.n).T
            word -= row_erasures @ erasure_values

        if column_rank:
            syndrome = self.syndrome(word)
            weights = right_solve(syndrome[:column_rank], small_g.T)
            word -= symbols_to_matrix(weights, self.n) @ column_erasures

        if not self.is_codeword(word):
            return self._failure(original, "residual syndrome is non-zero")
        correction_rank = binary_rank(original - word)
        return DecodingResult(
            codeword=word,
            message=word[:, : self.k],
            success=True,
            correction_rank=correction_rank,
        )

    def decode_to_codeword(self, received, **kwargs):
        return self.decode(received, **kwargs).require_success()

    def _decode_unknown_error(
        self,
        word,
        syndrome,
        capacity,
        *,
        column_rank,
        row_rank,
        gamma,
        lambda_coefficients,
    ):
        if capacity < 1:
            return None
        t = capacity
        matrix = self.field.Zeros((t, t))
        for i in range(t):
            for j in range(t):
                matrix[i, j] = syndrome[i + j] ** (2 ** (self.n - j))
        while t > 1 and np.linalg.det(matrix) == 0:
            t -= 1
            matrix = matrix[:t, :t]
        if np.linalg.det(matrix) == 0:
            return None

        powered_syndrome = self.field(
            [syndrome[t + i] ** (2 ** (self.n - i)) for i in range(t)]
        )
        sigma = right_solve(powered_syndrome, matrix)
        locators = independent_roots(sigma, self.field(0))
        if locators.size < t:
            return None
        locators = locators[:t]

        root_matrix = self.field.Zeros((t, t))
        for i in range(t):
            root_matrix[:, i] = locators ** (2**i)
        basis = right_solve(syndrome[:t], root_matrix)

        if row_rank:
            locators, basis = basis, locators
            for i in range(t):
                roots = independent_roots(lambda_coefficients[:row_rank], basis[i])
                if roots.size == 0:
                    return None
                basis[i] = roots[0]
            basis = basis ** (2 ** ((self.n - self.k - column_rank) - 1))
        if column_rank:
            for i in range(t):
                roots = independent_roots(gamma[:column_rank], locators[i])
                if roots.size == 0:
                    return None
                locators[i] = roots[0]

        error = symbols_to_matrix(basis, self.n) @ symbols_to_matrix(locators, self.n).T
        return word - error

    def _coefficient_matrix(self, coefficients, rows: int, columns: int):
        matrix = self.field.Zeros((rows, columns))
        degree = coefficients.size - 1
        for i in range(rows):
            for j in range(columns):
                offset = i - j
                if 0 <= offset <= degree:
                    matrix[i, j] = coefficients[offset] ** (2**j)
        return matrix

    def _reverse_frobenius(self, syndrome):
        length = syndrome.size
        powered = self.field(
            [syndrome[i] ** (2 ** (self.n - i)) for i in range(length)]
        )
        return powered[::-1]

    def _optional_matrix(self, value, shape):
        rows, columns = shape
        if value is None:
            return GF2.Zeros((rows or 0, columns or 0))
        matrix = as_binary_matrix(value)
        if rows is not None and matrix.shape[0] != rows:
            raise ValueError(f"expected {rows} rows, got {matrix.shape[0]}")
        if columns is not None and matrix.shape[1] != columns:
            raise ValueError(f"expected {columns} columns, got {matrix.shape[1]}")
        return matrix

    def _failure(self, received, reason: str):
        return DecodingResult(
            codeword=received,
            message=None,
            success=False,
            correction_rank=0,
            reason=reason,
        )
