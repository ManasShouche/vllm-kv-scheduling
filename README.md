# Cost-aware KV-cache eviction in vLLM

When vLLM runs out of KV-cache blocks it preempts a running request, frees its blocks,
and later recomputes that request's prefill from scratch. By default the victim is the
last request in the running queue (the most recently admitted), regardless of how much
work it has already done.

This project asks a narrow question: **if the scheduler instead evicts the eligible
request that is cheapest to rebuild, how much repeated prefill disappears, and what
does it cost in latency?** It includes an open-loop benchmark client, request-level
scheduler tracing, the eviction policy as a patch to vLLM 0.22.1, and a held-out
evaluation whose pass/fail criteria were fixed before it ran.

## Result

Setup: one NVIDIA A10G, vLLM 0.22.1, Qwen2.5-3B-Instruct, KV cache capped at 1 GiB,
mixed 2k/8k/12k-token prompts with short (64) and long (2048) outputs. Three held-out
seeds, each run as a fresh server per arm.

![Recomputed positions and per-request completion change on three held-out seeds](docs/figures/heldout.svg)

| Seed | Recomputed positions, default → cost-aware | Reduction | Pre-registered screen |
|---|---:|---:|---|
| 201 | 12,877 → 2,988 | 77% | pass |
| 202 | 8,740 → 2,737 | 69% | pass |
| 203 | 19,233 → 19,232 | 0% | fail: no eligible cheaper victim |

- On two of three seeds the policy removed 69–77% of repeated prefill work.
- Every seed passed the latency guardrails: p95 TTFT and streaming gaps within 1.10×
  of baseline, throughput at least 0.95×, no extra failures, no lower SLO attainment.
  Throughput was unchanged (within 0.03%), so less recomputation did not become
  more output at this load.
- On seed 203 the default victim was already the only eligible one, so the
  policy never changed a decision. The full screen required every seed to pass, so
  it failed.
- Eviction moves waiting time between requests. Of 149 matched requests,
  most changed by well under a second, but three finished more than 1 s later
  (worst +19.7 s) and four finished more than 1 s earlier (best −19.0 s). Aggregate
  guardrails do not show this.

So it is a real mechanism with a workload-dependent payoff, not a general speedup.
Three seeds on one GPU and one model is a small sample. Details are in
[docs/results.md](docs/results.md).

## How it works

`lab/eviction.py` holds the policy (about 30 lines). Under KV pressure, vLLM may only
evict requests in the not-yet-scheduled part of the running queue. Among those that
hold blocks, the policy picks the one with the fewest computed tokens. It keeps
vLLM's default victim unless the saving is at least 5%. A variant (`evict_fair`)
also weights cost by how often a request has already been preempted.

The rest of the harness exists to make the comparison trustworthy:

| Path | Purpose |
|---|---|
| `lab/workload.py`, `lab/collect.py` | Seeded open-loop arrival schedules; streaming (SSE) client that records every event |
| `lab/scheduler_trace.py`, `lab/trace_audit.py` | Per-request scheduler trace: preemptions, recomputed positions, lifecycle checks |
| `lab/eviction.py`, `scripts/extend_eviction.py` | The policy and the script that installs it into vLLM's scheduler |
| `lab/audit.py`, `lab/compare.py`, `lab/analyze.py` | Validate each run, then compare arms request-by-request |
| `lab/headroom.py`, `lab/feasibility.py` | An earlier admission-control experiment (it failed; see history) |
| `configs/` | Every experiment's configuration; `cost-heldout-lock.json` pins the held-out hashes |
| `results/heldout/` | Per-arm summaries, per-seed gate results, all 149 paired request records |
| `vendor/` | The P-PAS scheduler patch used as the starting comparison, unmodified |

## Run it locally (no GPU)

Python 3.12:

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements-client.txt
python -m unittest discover -s tests            # 86 tests, 2 skipped without a vLLM checkout
python scripts/summarize_public_results.py      # recompute the table above from results/heldout
python scripts/plot_heldout.py                  # redraw the figure
python -m lab.selfcheck --output /tmp/kvlab-selfcheck
```

The self-check starts a local fake SSE server and runs the whole collect → audit →
compare pipeline on six synthetic arms. It does no model inference.

GPU runs need a dedicated Linux host with an NVIDIA GPU; see
[docs/reproduction.md](docs/reproduction.md).

## Documents

- [docs/results.md](docs/results.md): held-out results, guardrails and per-request fairness
- [docs/methodology.md](docs/methodology.md): workload, metrics, pass criteria and known measurement limits
- [docs/experiment-history.md](docs/experiment-history.md): every experiment in the series, including the ones that failed
- [docs/reproduction.md](docs/reproduction.md) and [docs/data-access.md](docs/data-access.md): rerunning on a GPU, and the raw trace archive

## Attribution

The baseline comparison uses the [P-PAS](https://github.com/TimoSaemann/ppas-vllm)
scheduler patch, vendored unmodified at `f36197d` with its Apache-2.0 license (see
`NOTICE` and `vendor/provenance.json`). Built on [vLLM](https://github.com/vllm-project/vllm).
Project code is Apache-2.0.
