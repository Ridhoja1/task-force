# `task-force:spec-ops` Benchmark History Index

Consolidated headless test transcript archive — **1 Markdown file per release or test group**. Temporary Antigravity CLI test sessions are automatically purged after archiving via [`benchmarks/archive_cleanup.py`](../archive_cleanup.py).

| Tag | Release / Group Description | Sessions | Time Range | Size | Archive |
| :--- | :--- | ---: | :--- | ---: | :--- |
| `smoke` | Provider Smoke Verification (`agy_provider.py`) | `1` | `2026-12-08 13:08 .. 2026-12-08 13:08` | `1,175 B` | [smoke.md](./smoke.md) |
| `v0.2` | Alpha Spec-Ops Baseline (`v0.2.0` — pre-gate baseline) | `28` | `2026-12-08 13:15 .. 2026-12-08 13:22` | `109,727 B` | [v0.2.md](./v0.2.md) |
| `v0.3` | Token-Compressed Release (`v0.3.0` — isolated baseline) | `24` | `2026-12-08 13:56 .. 2026-12-08 14:08` | `57,791 B` | [v0.3.md](./v0.3.md) |
| `v0.3.1` | Generalist 10-Unit + Neon/Helium PACE (`v0.3.1` — Tier 1/2 + 10-case Promptfoo) | `40` | `2026-12-19 04:08 .. 2026-12-19 04:26` | `89,299 B` | [v0.3.1.md](./v0.3.1.md) |
| `v0.3.2` | OODA Battle Drills + Link 16 Delta/CCIR + Smart Gate Hooks + Test Suite v2 (`v0.3.2` — 3-arm + Smart Gate + `t9`–`t12` + 12-case Promptfoo) | `71` | `2026-12-22 07:06 .. 2026-12-22 08:54` | `187,254 B` | [v0.3.2.md](./v0.3.2.md) |
| `v0.3.3` | Post-Audit Security Hardening + Windows Parity + Live Verification (`v0.3.3` — PR #1/#2 + full 5-task 3-arm + `t9`–`t12` + 12-case Promptfoo) | `84` | `2026-12-22 16:30 .. 2026-12-22 17:10` | `197,612 B` | [v0.3.3.md](./v0.3.3.md) |
| `v0.3.4` | Flash-to-Bang Core + Tuning + Final `DELTA` Patch (`v0.3.4` — CoD/SoT latency + real-schema 3-hook watchdog + Frozen Baseline harness + `t13`–`t16` + 16-case Promptfoo `32/32`) | `135` | `2026-12-30 23:22 .. 2026-12-31 03:03` | `246,636 B` | [v0.3.4.md](./v0.3.4.md) |

## Benchmark Reports

- [`BENCHMARK_REPORT_v0.3.4.md`](../BENCHMARK_REPORT_v0.3.4.md) — `v0.3.4` Flash-to-Bang Core & Tuning (`t1,t4,t6,t13`–`t16` `-72.6%` thinking / `-55.9%` out / `-36.7%` time vs frozen baseline; Promptfoo `16/16` strict radio)
- [`BENCHMARK_REPORT_v0.3.3.md`](../BENCHMARK_REPORT_v0.3.3.md) — `v0.3.3` post-audit verification (full 5-task 3-arm, `t9`–`t12` Office/Design/Heavy, stricter Promptfoo 12-case)
- [`BENCHMARK_REPORT_v0.3.2.md`](../BENCHMARK_REPORT_v0.3.2.md) — `v0.3.1` vs `v0.3.2` (3-arm `hooks OFF` vs `hooks ON`, OODA Battle Drills, Link 16 Delta/CCIR, 12-case Promptfoo)
- [`BENCHMARK_REPORT_v0.3.1.md`](../BENCHMARK_REPORT_v0.3.1.md) — `v0.3.0` vs `v0.3.1` (multi-domain Tier 1/2, thinking/latency/cache/reread telemetry, 10-case Promptfoo)
- [`BENCHMARK_REPORT_v0.3.md`](../BENCHMARK_REPORT_v0.3.md) — `v0.2.0` vs `v0.3.0` (Spawn Gate & ACP-125 radio compression baseline)
