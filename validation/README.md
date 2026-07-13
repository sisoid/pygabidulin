# SageMath cross-validation

The validation reconstructs the exact systematic code independently in
SageMath. It uses the same irreducible polynomial and polynomial basis, builds
the Moore parity-check matrix, solves for the systematic generator, and
compares both matrices, the encoded symbols, and the zero syndrome.

```bash
python -m pip install -e .
python validation/cross_validate.py
```

The integration test is skipped when `sage` is not on `PATH`. The dedicated
GitHub Actions workflow runs it inside the SageMath 10.8 container.

This exact comparison intentionally does not call Sage's Gao decoder: Sage's
public encoder uses an evaluation representation, while pygabidulin exposes a
systematic representation of the dual construction. The benchmark exercises
the public Gao decoder separately and records this distinction.
