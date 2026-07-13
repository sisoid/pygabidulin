git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-kuSs5VQi' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-HCs4ZKdU' (errno=Operation not permitted)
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
