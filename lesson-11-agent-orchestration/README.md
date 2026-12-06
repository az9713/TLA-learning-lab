# Lesson 11 — Verified coding-agent orchestration

Read `lesson.html` (self-contained HTML). Original curriculum source: https://github.com/az9713/tla-plus-learning-lab/blob/main/curriculum.json (blob d3ea11cc1c8915d9a67099d72aa720a3172cd867). This is an independent extension; no repository changes were made.

## Run locally (Windows PowerShell, Git Bash, Linux or macOS)

Install Java 11+ and Python 3.10+. Get `tla2tools.jar` from the official TLA+ releases https://github.com/tlaplus/tlaplus/releases/ and place it in this directory. From the extracted directory:

```
python check_model.py
python check_model.py --attempts 4 --sends 3 --output results/mirror-expanded.json
python run_tlc.py tla2tools.jar
```

Direct TLC invocation from `models/`:

```
java -cp ../tla2tools.jar tlc2.TLC -workers 1 -config safe.cfg AgentOrchestration.tla
java -cp ../tla2tools.jar tlc2.TLC -workers 1 -config live.cfg AgentOrchestration.tla
java -cp ../tla2tools.jar tlc2.TLC -workers 1 -config broken-gate.cfg AgentOrchestration.tla
```

To parse separately: `java -cp ../tla2tools.jar tla2sany.SANY AgentOrchestration.tla`.

The five intentionally negative configurations should return counterexamples; the runner distinguishes expected property violations from other errors. Full logs go to `results/tlc/`. TLC was unavailable in the creation environment. The supplied configs are intended to run as-is but have not been parsed by SANY/TLC. The independent Python checker was executed twice and is not a TLA+ interpreter.

`models/AgentOrchestration.tla` is shared by eight config variants. `results/mirror.json` and `results/mirror-expanded.json` contain full shortest witnesses and statistics. See the HTML for mathematical proofs, harness design, and exercises. All effects here are abstract; no network requests or repository writes are performed by either checker.
