# TLA+ Learning Lab

Read the [HTML course](https://az9713.github.io/TLA-learning-lab/) or open [project-proposal.html](project-proposal.html) locally. The [repository](https://github.com/az9713/TLA-learning-lab) is named TLA-learning-lab; the course title is TLA+ Learning Lab. GitHub Pages deploys from main at the repository root; index.html opens the guide.

The guide has two accessible tabs: Tutorial and Projects (18). Ten foundational lessons introduce TLA+ to mathematically experienced newcomers; [Lesson 11](lesson-11-agent-orchestration/lesson.html) applies the ideas to coding-agent orchestration. Lessons 12–18 extend the course through crash recovery, dependency graphs, merge races, verification quorums, resource scheduling, adaptive policies and refinement. All eight advanced lessons are linked from the map and each is a self-contained offline HTML page. Save the whole repository for all relative downloads and navigation. With JavaScript disabled, both main-guide sections remain readable.

The theoretical treatment includes state/action semantics, least-fixed-point reachability, temporal satisfaction, inductive strengthenings, fairness, well-founded progress and refinement. The foundational sequence has forty exercises with worked answers; Lesson 11 has seven, and Lessons 12–18 add twenty-eight: 75 worked exercises altogether. Mathematical arguments are hand-worked and distinguished from finite TLC results; no proof-assistant verification is claimed.

There are eighteen model modules and 66 source configurations. The [HTML verification report](verification.html) covers thirty foundational TLC experiments and sixteen Lesson 11 experiments and 56 further advanced experiments, each advanced module at two bounds: 102 experiments altogether. Exact hashes and provenance are in verification-results.json, lesson-11-agent-orchestration/results/tlc.json, and lessons/*/verification.json.

## Read all 18 lessons on GitHub Pages

[Open the course map](https://az9713.github.io/TLA-learning-lab/project-proposal.html#course-map), or go directly to a lesson below. Lessons 1–10 are complete sections of the main guide; their links select the Projects tab and scroll to the lesson. Lessons 11–18 each have a separate HTML page. All eighteen are published on GitHub Pages, and the HTML remains readable offline.

<!-- LESSON_LINKS_START -->
| Lesson | Read on GitHub Pages |
| --- | --- |
| 1 | [Bounded counter](https://az9713.github.io/TLA-learning-lab/project-proposal.html#lesson-01-counter) |
| 2 | [One traffic light](https://az9713.github.io/TLA-learning-lab/project-proposal.html#lesson-02-traffic) |
| 3 | [A lockable door](https://az9713.github.io/TLA-learning-lab/project-proposal.html#lesson-03-door) |
| 4 | [A one-item vending machine](https://az9713.github.io/TLA-learning-lab/project-proposal.html#lesson-04-vending) |
| 5 | [The last seat](https://az9713.github.io/TLA-learning-lab/project-proposal.html#lesson-05-seat) |
| 6 | [A tiny FIFO queue](https://az9713.github.io/TLA-learning-lab/project-proposal.html#lesson-06-fifo) |
| 7 | [Two toy wallets](https://az9713.github.io/TLA-learning-lab/project-proposal.html#lesson-07-wallets) |
| 8 | [Two people, one shared tool](https://az9713.github.io/TLA-learning-lab/project-proposal.html#lesson-08-mutex) |
| 9 | [Two-worker render queue with one retry](https://az9713.github.io/TLA-learning-lab/project-proposal.html#lesson-09-retry) |
| 10 | [A message and a lost acknowledgement](https://az9713.github.io/TLA-learning-lab/project-proposal.html#lesson-10-message) |
| 11 | [Verified coding-agent orchestration](https://az9713.github.io/TLA-learning-lab/lesson-11-agent-orchestration/lesson.html) |
| 12 | [Crash recovery and durable deduplication](https://az9713.github.io/TLA-learning-lab/lessons/12-crash-recovery/lesson.html) |
| 13 | [Dependency graphs and stale downstream work](https://az9713.github.io/TLA-learning-lab/lessons/13-dependency-graphs/lesson.html) |
| 14 | [Merge races and compare-and-swap](https://az9713.github.io/TLA-learning-lab/lessons/14-merge-races/lesson.html) |
| 15 | [Verification quorums and intersecting evidence](https://az9713.github.io/TLA-learning-lab/lessons/15-verification-quorums/lesson.html) |
| 16 | [Resource scheduling, capacity and starvation](https://az9713.github.io/TLA-learning-lab/lessons/16-resource-scheduling/lesson.html) |
| 17 | [Adaptive orchestration and policy epochs](https://az9713.github.io/TLA-learning-lab/lessons/17-adaptive-policies/lesson.html) |
| 18 | [Refinement from staged writes to an abstract counter](https://az9713.github.io/TLA-learning-lab/lessons/18-refinement/lesson.html) |
<!-- LESSON_LINKS_END -->

## Automated checking

[Model-checking CI](https://github.com/az9713/TLA-learning-lab/actions/workflows/model-checking.yml) runs on main pushes, pull requests and manual dispatch. It:

- Rebuilds all nine lesson HTML surfaces and rejects uncommitted generated changes.
- Checks source hashes, local links and exact embedded Python source listings.
- Parses all eighteen modules with SANY and checks 102 TLC expectations.
- Reruns the independent Lesson 11 Python mirror at both documented bounds.
- Runs Playwright navigation tests in Chromium and Firefox against a local server under the same /TLA-learning-lab/ path as Pages. The tests cover both tabs, arrow-key wrapping, Home/End, Tab/Shift+Tab focus, all eighteen course-map links, Next links, advanced lesson/report round trips, model downloads, deep links and browser history, and the no-JavaScript reading fallback.
- Retains logs and JSON summaries as artifacts for seven days.

The browser job runs alongside model checking. It tests the generated HTML without depending on the public Pages deployment or external assets. Browser exceptions and unexpected external requests fail the tests. An HTML report is retained for seven days, with screenshots and traces on failure. Browser coverage is functional navigation testing, not a complete accessibility audit or a pixel-by-pixel visual review.

To reproduce browser checks with Node.js 20+ available:

    npm ci --ignore-scripts
    npx playwright install chromium firefox
    npm run test:browser

Rebuild the HTML with the maintenance commands below before checking an edited lesson. Playwright starts and stops the loopback-only test server automatically. Reports go to ignored output/playwright/; open them with npm run test:browser:report. On a fresh Linux machine, use npx playwright install --with-deps chromium firefox to include system libraries. Package and browser versions are locked through package-lock.json and the pinned Playwright version. No globally installed Node packages are required.

The official TLC 1.7.4 release JAR is pinned by SHA-256. Actions are pinned by commit, permissions are read-only, and no secrets are needed. Named invariant violations and configured temporal failures are deliberate negative tests; parser errors, timeouts and unrelated failures do not pass.

With existing Java 11+, Python 3.10+ and the official tools JAR, reproduce all TLC experiments from the repository root:

    python scripts/verify_models.py --jar PATH_TO/tla2tools.jar --output PATH_TO/check-results

This runner downloads and installs nothing. --java selects an existing runtime. The older scripts/check-models.ps1 remains available for the thirty foundational experiments.

## Grok Build lesson correctness review

In addition to the recorded TLC evidence above, a Grok Build Project review checked whether the lesson material is correct as teaching content: specs presented as correct must parse and model-check for the properties the lesson claims, and exercises, solutions, and prose must match the specs. Style nits were skipped unless they made the material wrong. Findings are in [grok-build-verification/](grok-build-verification/):

- [lessons-01-09.md](grok-build-verification/lessons-01-09.md) — foundational lessons 1–9
- [lessons-10-18.md](grok-build-verification/lessons-10-18.md) — lesson 10 through the advanced sequence

### How the review was done

1. Obtain the official TLA+ tools 1.7.4 `tla2tools.jar` and verify its SHA-256 (`936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88`).
2. Parse each module in scope with SANY.
3. Run TLC with one worker on every configuration the lesson publishes, expecting repaired safety and fair progress to pass, and each deliberate defect or unfair liveness case to fail on the named invariant or temporal property.
4. For Lessons 11–18, also check the documented second bound (Lesson 11: 3 attempts / 2 sends and 4 / 3; Lessons 12–18: both `Limit` values in `extension-curriculum.json`).
5. Read each lesson’s prose, exercises, and worked answers against the `.tla` module and configs; record wrong formulas, broken modules, impossible exercises, incorrect answers, and contradictions.
6. Compare fresh TLC distinct-state counts with the published verification tables where those exist.

These markdown reports are independent of CI’s machine-checked pass/fail ledger. CI still owns reproducible SANY/TLC expectation checking; the Grok Build reports add a human-readable audit of narrative and exercise correctness.

## Maintenance

curriculum.json contains foundational lesson text, models and configurations; theory.json contains their formal arguments. advanced-lessons.json integrates all eight advanced modules and their evidence. extension-curriculum.json indexes Lessons 12–18; each lessons/ directory holds its authoritative model, configurations, Markdown authoring source, verification record and generated reader-facing HTML. Reader-facing documentation is HTML.

In a development virtual environment with Node.js and Python available:

    python -m pip install -r requirements-dev.txt
    node scripts/build-course.mjs
    python lesson-11-agent-orchestration/build_html.py
    python scripts/build-extensions.py
    node scripts/check-site.mjs
    python -m unittest discover -s tests -v

Recheck changed models before replacing a published verification record. Builds label a result verified only when current source and configuration hashes match the recorded evidence. CI retains fresh run evidence as artifacts without rewriting historical records on every run.
