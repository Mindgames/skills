---
name: python-performance-optimization
description: Diagnose and improve Python performance with reproducible CPU, memory, I/O, and database evidence. Use for slow code, latency, throughput, memory growth, or benchmark regressions; do not use for speculative micro-optimization.
---

# Python Performance Optimization

## Outcome

Find the measured bottleneck, make the smallest root-cause improvement, and prove the result without changing behavior.

## Workflow

1. Define the performance contract.
   - Name the workload, input size, environment, target metric, and acceptable budget.
   - Capture correctness constraints and the command that reproduces the problem.
   - If the goal is unclear, establish it before editing.

2. Record a baseline.
   - Use the production-representative path and fixed inputs.
   - Report repetitions, warm-up policy, median and a tail percentile when meaningful.
   - Capture CPU, wall time, peak memory, I/O, query count, or allocation data according to the symptom.

3. Select the narrowest useful profiler.
   - CPU call cost: `python3 -m cProfile`, then line profiling only inside confirmed hotspots.
   - Live sampling: `py-spy` when attaching is authorized and operationally safe.
   - Memory growth: `tracemalloc`; use a memory profiler when line-level evidence is needed.
   - I/O or database latency: existing tracing, query plans, request timing, and call counts.
   - Microbenchmarks: `timeit` or the repository's benchmark harness.

4. Diagnose before changing code.
   - Rank hotspots by cumulative impact, not visual complexity.
   - Classify the cause: algorithm/data structure, redundant work, allocation/copying, I/O/query pattern, serialization, contention, or concurrency model.
   - Check whether the apparent hotspot is waiting on a downstream dependency.

5. Optimize at the root.
   - Prefer eliminating work, reducing complexity, batching, or improving data access over syntax tricks.
   - Add caching, async work, multiprocessing, vectorization, or native code only when the profile and workload justify their complexity.
   - Preserve readability and remove superseded code.

6. Prove the change.
   - Run correctness tests first, then repeat the same benchmark in the same environment.
   - Compare like-for-like distributions and resource use; state variance and sample size.
   - Add a regression benchmark only when it will be stable and maintained.

## Guardrails

- Never claim a speedup from one run or mismatched workloads.
- Do not install profiler dependencies when built-in or repository-native evidence is sufficient.
- Do not attach to production processes or generate heavy profiles without authorization.
- Treat lower latency that increases cost, memory, or failure rate as a tradeoff, not an unconditional win.
- Use `python3`, not an assumed `python` alias.

## Report

Return: baseline, profiler evidence, diagnosed cause, change, before/after result, correctness checks, tradeoffs, and remaining uncertainty. Distinguish measured facts from hypotheses.

## Deferred Reference

Read [references/legacy-guide.md](references/legacy-guide.md) only when concrete profiler syntax or examples for caching, batching, NumPy, async I/O, multiprocessing, database queries, or memory analysis are needed. Its examples are a pattern library, not evidence that a technique fits the current workload.
