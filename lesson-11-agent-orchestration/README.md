# Lesson 11 — Verified coding-agent orchestration

Read [lesson.html](lesson.html), the self-contained reader-facing lesson. It extends foundational projects 09 (RetryQueue) and 10 (LostAck) and is linked from the main course map.

## Verification

SANY parsed and semantically analyzed the module. All eight TLC configurations produced the expected outcomes at both documented bounds (3 attempts / 2 sends and 4 attempts / 3 sends): three positive checks, three named invariant counterexamples and two temporal counterexamples per bound. The exact source hashes, tool version and exit codes are in [results/tlc.json](results/tlc.json); the course report is [verification.html](../verification.html#lesson-11-verification).

The independent Python mirror also matched all sixteen expectations. It is not a TLA+ interpreter or an equivalence proof. Hand-worked mathematical arguments are labeled separately; no proof assistant was run.

## Reproduce

With an existing Java 11+ runtime, Python 3.10+ and the official checksum-pinned tools JAR, run from this directory:

    python check_model.py
    python check_model.py --attempts 4 --sends 3 --output results/mirror-expanded.json
    python run_tlc.py PATH_TO/tla2tools.jar --expanded

Obtain the JAR from the [official TLA+ releases](https://github.com/tlaplus/tlaplus/releases/tag/v1.7.4). The runner downloads and installs nothing. It keeps raw logs and its summary under ignored results/tlc/. A nonzero exit for the designated violation is expected; arbitrary tool errors fail the test.

The root GitHub Actions workflow checks all eighteen models and 102 expectations, reruns the Python mirror at both bounds, and retains logs and summaries for seven days. To reproduce all TLC checks from the repository root:

    python scripts/verify_models.py --jar PATH_TO/tla2tools.jar --output PATH_TO/check-results

## Rebuild the HTML

The model and source files are authoritative. Install the pinned development dependency in a virtual environment if needed, then run from the repository root:

    python -m pip install -r requirements-dev.txt
    python lesson-11-agent-orchestration/build_html.py
    python -m unittest discover -s tests -v

The builder inserts escaped source listings after Markdown rendering, preserving indentation. Regression tests extract them from the HTML, compare them with the files and compile the embedded Python. The independent checker source has not been altered.
