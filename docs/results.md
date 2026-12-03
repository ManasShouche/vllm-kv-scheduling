# Held-out results (14 October 2026)

Six arms on one A10G: the cost-aware policy (`evict_cost`) against vLLM's default victim
(`fixed_512`, 512-token prefill chunks), on seeds 201, 202 and 203. Neither these seeds
nor their outputs were used to develop the policy. The policy code, configuration and
arm order were hashed into `configs/cost-heldout-lock.json` before the run, and the
archive checksum and all six artifact and trace audits passed afterwards. No seed was
replaced and nothing was retuned.

## Pass criteria (fixed in advance)

Each seed had to pass on its own; results were not pooled.

- p95 TTFT ≤ 1.10× baseline, in both the short-output and long-output phase
- median worst streaming gap ≤ 1.10× baseline
- throughput ≥ 0.95× baseline
- no extra failed requests and no lower joint SLO attainment
- at least 50% fewer recomputed positions, and at least one decision where the policy
  actually picked a different victim

## Mechanism

| Seed | Default | Cost-aware | Reduction | Changed a victim | Screen |
|---|---:|---:|---:|---|---|
| 201 | 12,877 | 2,988 | 76.8% | yes | pass |
| 202 | 8,740 | 2,737 | 68.7% | yes | pass |
| 203 | 19,233 | 19,232 | 0.0% | no | fail |

All three seeds passed every latency, streaming, throughput, failure and SLO guardrail.
Throughput ratios were 1.0000, 1.0000 and 1.0003. Seed 203 failed only the mechanism
criterion: whenever eviction happened, no eligible request was more than 5% cheaper than
the default victim. The overall screen therefore failed.

## Per-request effect

All 149 non-warmup requests completed in both arms, so every request can be paired with
itself. Positive means the request finished later under the cost-aware policy.

| Seed | Pairs | Median | p95 | Worst slower | Best faster |
|---|---:|---:|---:|---:|---:|
| 201 | 51 | +0.001 s | +0.06 s | +19.69 s | −18.97 s |
| 202 | 44 | −0.003 s | +0.11 s | +8.92 s | −8.64 s |
| 203 | 54 | −0.008 s | +0.01 s | +0.07 s | −0.25 s |

The policy shifts waiting time between requests. A request that would have been evicted
under the default now keeps running, and a cheaper request waits instead. The typical
request is unaffected, but a few individual requests move by up to 20 seconds in either
direction. No request was preempted more than once in either arm.

All paired records, split by phase and prompt length, are in
`results/heldout/independent-fairness.json`.

## What this does and does not show

It shows that victim choice can remove most repeated prefill on some workloads without
hurting aggregate latency. It does not show a throughput gain, statistical significance
(three seeds), or results on other GPUs, models or real traffic. It is not compared
against a published preemption-aware scheduler beyond the P-PAS patch.

The obvious next step is a cost rule that also accounts for how long a request has
already waited. That would bound the individual slowdowns, and it would need its own
held-out run.
