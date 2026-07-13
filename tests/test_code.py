git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-VvhZc06y' (errno=Operation not permitted)
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
git: error: couldn't create cache file '/tmp/xcrun_db-31VLf6KW' (errno=Operation not permitted)
import galois
import numpy as np

from gabidulin import GabidulinCode, binary_rank

GF2 = galois.GF2


def random_full_rank(rng, shape, rank):
    if rank == 0:
        return GF2.Zeros(shape)
    while True:
        matrix = GF2(rng.integers(0, 2, size=shape))
        if binary_rank(matrix) == rank:
            return matrix


def random_rank_error(rng, n, rank):
    if rank == 0:
        return GF2.Zeros((n, n))
    while True:
        left = random_full_rank(rng, (n, rank), rank)
        right = random_full_rank(rng, (rank, n), rank)
        error = left @ right
        if binary_rank(error) == rank:
            return error


def test_encoder_is_systematic_and_satisfies_parity_check():
    rng = np.random.default_rng(11)
    code = GabidulinCode(6, 3)
    message = GF2(rng.integers(0, 2, size=(6, 3)))
    codeword = code.encode(message)
    assert np.array_equal(codeword[:, :3], message)
    assert code.is_codeword(codeword)


def test_decode_without_errors():
    rng = np.random.default_rng(12)
    code = GabidulinCode(5, 2)
    message = GF2(rng.integers(0, 2, size=(5, 2)))
    codeword = code.encode(message)
    result = code.decode(codeword)
    assert result.success
    assert np.array_equal(result.message, message)


def test_random_rank_errors():
    rng = np.random.default_rng(13)
    code = GabidulinCode(6, 2)
    for _ in range(20):
        message = GF2(rng.integers(0, 2, size=(6, 2)))
        codeword = code.encode(message)
        received = codeword + random_rank_error(rng, 6, code.decoding_radius)
        result = code.decode(received)
        assert result.success, result.reason
        assert np.array_equal(result.codeword, codeword)


def test_errors_and_both_erasure_types():
    rng = np.random.default_rng(14)
    code = GabidulinCode(6, 2)
    for _ in range(20):
        message = GF2(rng.integers(0, 2, size=(6, 2)))
        codeword = code.encode(message)
        row_basis = random_full_rank(rng, (6, 1), 1)
        row_values = GF2(rng.integers(0, 2, size=(1, 6)))
        column_basis = random_full_rank(rng, (1, 6), 1)
        column_values = GF2(rng.integers(0, 2, size=(6, 1)))
        error = random_rank_error(rng, 6, 1)
        received = (
            codeword + row_basis @ row_values + column_values @ column_basis + error
        )
        result = code.decode(
            received,
            row_erasures=row_basis,
            column_erasures=column_basis,
        )
        assert result.success, result.reason
        assert np.array_equal(result.codeword, codeword)


def test_decoding_parameter_grid():
    rng = np.random.default_rng(15)
    code = GabidulinCode(6, 2)
    redundancy = code.n - code.k

    for error_rank in range(code.decoding_radius + 1):
        for row_rank in range(redundancy + 1):
            for column_rank in range(redundancy + 1):
                if 2 * error_rank + row_rank + column_rank > redundancy:
                    continue
                for _ in range(3):
                    message = GF2(rng.integers(0, 2, size=(6, 2)))
                    codeword = code.encode(message)
                    row_basis = random_full_rank(rng, (6, row_rank), row_rank)
                    row_values = GF2(rng.integers(0, 2, size=(row_rank, 6)))
                    column_basis = random_full_rank(rng, (column_rank, 6), column_rank)
                    column_values = GF2(rng.integers(0, 2, size=(6, column_rank)))
                    error = random_rank_error(rng, 6, error_rank)
                    received = (
                        codeword
                        + row_basis @ row_values
                        + column_values @ column_basis
                        + error
                    )

                    result = code.decode(
                        received,
                        row_erasures=row_basis,
                        column_erasures=column_basis,
                    )
                    assert result.success, (
                        error_rank,
                        row_rank,
                        column_rank,
                        result.reason,
                    )
                    assert np.array_equal(result.codeword, codeword)


def test_rejects_dependent_erasure_basis():
    code = GabidulinCode(5, 2)
    codeword = code.encode(GF2.Zeros((5, 2)))
    dependent = GF2([[1, 1], [0, 0], [0, 0], [0, 0], [0, 0]])
    result = code.decode(codeword, row_erasures=dependent)
    assert not result.success
    assert "full rank" in result.reason
