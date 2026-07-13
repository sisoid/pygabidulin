# pygabidulin

`pygabidulin` is a lightweight implementation of binary Gabidulin rank-metric
codes for ordinary Python. It supports full rank errors, known row-erasure
spaces, and known column-erasure spaces without requiring SageMath.

The project is a tested Python port and modernization of the original
[MATLAB implementation](https://github.com/sisoid/rank_code).

> **Status:** alpha research and educational software. The root finder in the
> first release enumerates GF(2^n), so it is intended for small parameters.
> This package is not a constant-time cryptographic implementation.

## Installation

```bash
python -m pip install -e '.[test]'
```

## Quick start

```python
import galois
from gabidulin import GabidulinCode

code = GabidulinCode(n=6, k=2)
message = galois.GF2.Random((6, 2), seed=1)
codeword = code.encode(message)

# Add a rank-one error.
left = galois.GF2.Random((6, 1), seed=2)
right = galois.GF2.Random((1, 6), seed=3)
received = codeword + left @ right

result = code.decode(received)
assert result.success
assert (result.message == message).all()
```

For a code with minimum rank distance `d = n - k + 1`, decoding is guaranteed
when

```text
2 * full_error_rank + row_erasures + column_erasures <= d - 1.
```

## Representation

The initial API deliberately matches the MATLAB implementation:

- a message is an `n x k` matrix over GF(2);
- a codeword is an `n x n` matrix over GF(2);
- internally, each matrix column is one symbol in GF(2^n);
- matrix row 0 is the coefficient of `1`, row 1 of `x`, and so forth.

## Visual walkthrough

[`notebooks/errors_and_erasures.ipynb`](notebooks/errors_and_erasures.ipynb)
shows a systematic codeword, an unknown rank-one error, both known erasure
spaces, and the decoded result as binary-matrix heatmaps. The deterministic
example lies exactly on the boundary `2t + v + l = n - k` and is stored with
its executed outputs.

Install the notebook dependencies and run it again with:

```bash
python -m pip install -e '.[notebook]'
jupyter nbconvert --to notebook --execute --inplace \
  notebooks/errors_and_erasures.ipynb
```

## SageMath validation

The project contains an independent SageMath reconstruction of the same
finite field, Moore parity-check matrix, systematic generator, encoded
symbols, and syndrome. Three deterministic cases are compared exactly:

```bash
python validation/cross_validate.py
```

The test skips locally if `sage` is unavailable. GitHub Actions runs it in a
SageMath 10.8 container, so the reference check remains part of CI. See
[`validation/README.md`](validation/README.md) for the representation details.

## Benchmarks

The benchmark harness measures warm-run medians for encoding and rank-one
error decoding. With SageMath on `PATH`, it adds the public Sage Gao decoder
for the same `(n, k)` cases:

```bash
python benchmarks/compare.py --repeat 7
```

The two packages expose different encoders (systematic versus evaluation), so
the result compares complete public implementations rather than individual
identical operations. See [`benchmarks/README.md`](benchmarks/README.md).

## Roadmap

- Replace exhaustive root enumeration with polynomial-time linear algebra.
- Support general code length `n <= m` over GF(2^m).
- Generalize the base field from GF(2) to GF(q).

## Algorithm notes

The first release preserves the syndrome-based structure of the MATLAB codec:
it constructs a systematic generator from a Moore parity-check matrix, derives
an error-span polynomial from the syndrome, and reconstructs the error from
its basis and locators. Known row- and column-erasure spaces are incorporated
before decoding the unknown error.

For comparison, SageMath provides a general Gabidulin implementation with a
Gao decoder based on skew-polynomial interpolation. The two implementations
therefore have different decoding paths and complementary use cases.

## References

- E. M. Gabidulin, "Theory of Codes with Maximum Rank Distance", 1985.
- D. Silva and F. R. Kschischang, "Fast Encoding and Decoding of Gabidulin
  Codes", 2009.
- A. Wachter-Zeh, "Decoding of Block and Convolutional Codes in Rank Metric",
  2013.
- [SageMath Gabidulin code documentation](https://doc.sagemath.org/html/en/reference/coding/sage/coding/gabidulin_code.html)
