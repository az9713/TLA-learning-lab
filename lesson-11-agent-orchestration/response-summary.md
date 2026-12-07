# Lesson 11 maintenance record

The published reader-facing material is [lesson.html](lesson.html). The lesson is now integrated with the eighteen-project course map and the shared verification report.

The model has three correctness boundaries: fenced lease authority, verification tied to an immutable revision, and durable receiver deduplication by a stable publication intent. Its hand-worked safety and progress arguments remain separate from finite checking and do not claim proof-assistant validation.

## Completed verification

SANY parsed and semantically analyzed the module. TLC 2.19 (official tools release 1.7.4) reproduced all eight expected outcomes at both 3 attempts / 2 sends and 4 attempts / 3 sends. See [results/tlc.json](results/tlc.json) for source hashes, bounds, exit codes and state counts.

Per bound: safe, live and success passed; broken-stale violated NoStale; broken-gate violated RevisionGate; broken-dup violated AtMostOne; unfair violated Progress; overclaim violated Success. The two corrected full-graph runs reached 870 and 5,306 distinct states. Negative TLC runs stop when they find a counterexample; their counts should not be confused with the Python mirror's complete graph sizes.

The independent mirror separately matched all sixteen expectations. Its original source and evidence files are preserved.

## Rendering and automation

Source listings are escaped and inserted after Markdown rendering. Regression tests verify exact source round trips and compile the embedded Python, addressing the former indentation defect. Lesson navigation returns to the course map and verification record.

GitHub Actions parses all eighteen modules, checks 102 TLC expectations, reruns both mirror bounds, validates the generated HTML and source hashes, and retains raw logs and summaries as short-lived artifacts. The workflow distinguishes intended property failures from tool errors and timeouts.
