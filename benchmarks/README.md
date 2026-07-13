# Benchmarks

The harness compares median warm-run encoding and rank-one error decoding for
the same `(n, k)` parameters. `pygabidulin` uses its systematic syndrome
decoder; SageMath uses its public evaluation encoder and Gao decoder. They
represent equivalent Gabidulin families, but not the same systematic encoder,
so the numbers compare implementations rather than identical instruction
sequences.

```bash
python benchmarks/compare.py --repeat 7
python benchmarks/compare.py --repeat 7 --output benchmark-results.md
```

When `sage` is absent, the command prints Python timings and says explicitly
that the Sage side was not measured. Timings are highly machine-dependent;
record the CPU, Python version, Sage version, and repeat count when publishing
results.

The first reproducible CI run is recorded in
[`results/sage-10.8-github-actions.md`](results/sage-10.8-github-actions.md).
