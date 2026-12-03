# Experiment history

The held-out result came after a series of experiments, most of which did not work.
They are listed here because they shaped the final design.

| Run | Outcome |
|---|---|
| Pilot (6 Oct) | 186/226 requests completed; the load was too high and 40 timed out. Lowered the load. |
| Low-load calibration (7 Oct) | Collection pipeline validated. No scheduler beat the default. |
| Seed 43 replication | A fixed 512-token chunk improved streaming SLOs but raised p95 TTFT by 21.9%, failing the 10% guard. |
| Telemetry (8 Oct) | 244/244 completed. Request-identity checks and an ABBA tracing-overhead screen passed. |
| Headroom controller (9 Oct) | Feedback-based admission cut recomputation by 53%, but TTFT rose 63% and throughput fell 8%. Failed; abandoned. |
| Eviction, first screen | A preemption cap of 2 caused four timeouts. Stopped before the candidate arms ran. |
| Eviction retry | 183/183 completed, but neither candidate ever changed a victim. Workload did not exercise the mechanism. |
| Mixed workload, seed 102 (13 Oct) | Cost policy cut recomputation 43%, below the 50% threshold; some requests were preempted more than once. |
| Held-out seeds 201–203 (14 Oct) | Two of three seeds passed; see [results.md](results.md). |

Raw archives for each run are kept privately ([data-access.md](data-access.md)); the
dates double as run identifiers.
