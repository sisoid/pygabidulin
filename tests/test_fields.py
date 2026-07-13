git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-1Y7wbMna' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-kxF2B7NR' (errno=Operation not permitted)
import galois
import numpy as np

from gabidulin import binary_rank, matrix_to_symbols, symbols_to_matrix


def test_matrix_symbol_round_trip():
    rng = np.random.default_rng(7)
    matrix = galois.GF2(rng.integers(0, 2, size=(6, 9)))
    symbols = matrix_to_symbols(matrix)
    assert np.array_equal(symbols_to_matrix(symbols), matrix)


def test_binary_rank_is_over_gf2():
    matrix = [[1, 0, 1], [0, 1, 1], [1, 1, 0]]
    assert binary_rank(matrix) == 2
