"""Gabidulin rank-metric codes for ordinary Python."""

from .code import DecodingResult, GabidulinCode
from .exceptions import DecodingFailure
from .fields import binary_rank, matrix_to_symbols, symbols_to_matrix

__all__ = [
    "DecodingFailure",
    "DecodingResult",
    "GabidulinCode",
    "binary_rank",
    "matrix_to_symbols",
    "symbols_to_matrix",
]
