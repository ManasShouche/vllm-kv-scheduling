# Methodology

## Workload

Prompts are synthetic token sequences of exact length (2048, 8192 or 12288 tokens), so
prompt size is controlled rather than estimated. Arrivals follow a seeded open-loop
Poisson schedule (0.05 requests/s) that does not wait for completions. Each run has two
8-minute phases, first 64-token outputs and then 2048-token outputs. The long outputs
are what push the 1 GiB KV cache into eviction. The first 30 s are warmup and excluded.

Every arm starts a fresh vLLM server with the same image, the same model revision
(`aa8e72537993ba99e69dfaafa59ed015b17504d1`) and synchronous scheduling with tracing
enabled.

## Metrics

- **Recomputed positions**: from the scheduler trace, the number of token positions a
  request had to prefill again after being preempted. This counts repeated scheduler
  work, not GPU milliseconds.
- **TTFT**: dispatch to first streamed text event. The analysis also reports latency
  from intended arrival time; the two differ when the client falls behind.
- **Streaming gap**: largest gap between non-empty SSE events for a request. SSE events
  are not tokens, so this approximates inter-token latency.
- **Throughput**: completed requests per second, including drain time.
- Failed and timed-out requests stay in every SLO denominator.

## Policy

Only requests in the unscheduled suffix of the running queue that hold KV blocks are
eligible. vLLM requires this so it can roll back cleanly. Cost is computed tokens.
The policy keeps the default victim unless the cheapest candidate is at least 5% cheaper.
This uses only information the scheduler already has, with no prediction of output
length.

## Known limitations

- One GPU type, one 3B model, synthetic prompts. p95 over ~50 requests per seed is
  exploratory, and p99 is not meaningful.
- Decision logging was on in the held-out run. Its overhead is included in all arms
  but was not measured separately (an earlier ABBA test bounded tracing overhead).
- The vendored P-PAS patch changes how vLLM clamps running-request context. It is kept
  as-is so the comparison is reproducible, not because that behavior is recommended.
