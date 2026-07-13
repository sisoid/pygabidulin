# SageMath 10.8 comparison

- Date: 2026-07-13
- Environment: GitHub Actions `ubuntu-24.04`, `sagemath/sagemath:10.8`
- Statistic: median of 5 warm runs; setup and JIT warm-up excluded
- Error: deterministic rank-one error
- Workflow: [run 29250077067](https://github.com/sisoid/pygabidulin/actions/runs/29250077067)

| n | k | implementation | encode, ms | decode, ms |
|--:|--:|:--|--:|--:|
| 4 | 2 | pygabidulin | 0.609 | 5.168 |
| 4 | 2 | SageMath Gao | 0.131 | 2.971 |
| 6 | 2 | pygabidulin | 0.602 | 5.767 |
| 6 | 2 | SageMath Gao | 0.132 | 4.851 |
| 8 | 4 | pygabidulin | 0.608 | 5.769 |
| 8 | 4 | SageMath Gao | 0.271 | 7.625 |

These numbers compare the complete public paths, not identical low-level
operations: pygabidulin uses a systematic encoder and syndrome decoder, while
SageMath uses its evaluation encoder and Gao decoder. Do not treat a single
small-parameter run as a general performance ranking.
