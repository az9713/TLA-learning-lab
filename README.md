# TLA+ Learning Lab

Read the [HTML course](https://az9713.github.io/TLA-learning-lab/) or open [project-proposal.html](project-proposal.html) locally. The [repository](https://github.com/az9713/TLA-learning-lab) is named TLA-learning-lab; the course title is TLA+ Learning Lab. GitHub Pages deploys from main at the repository root; index.html opens the guide.

The guide has two accessible tabs: Tutorial and Projects (11). Ten foundational lessons introduce TLA+ to mathematically experienced newcomers; [Lesson 11](lesson-11-agent-orchestration/lesson.html) applies the ideas to coding-agent orchestration. It is linked from the course map and is a separate self-contained offline HTML page. Save the whole repository to retain all relative downloads, or both HTML pages for embedded offline reading. With JavaScript disabled, both main-guide sections remain readable.

The theoretical treatment includes state/action semantics, least-fixed-point reachability, temporal satisfaction, inductive strengthenings, fairness, well-founded progress and refinement. The foundational sequence has forty exercises with worked answers; Lesson 11 has seven advanced exercises. Mathematical arguments are hand-worked and distinguished from finite TLC results; no proof-assistant verification is claimed.

There are eleven model modules and 38 source configurations. The [HTML verification report](verification.html) covers thirty foundational TLC experiments and sixteen Lesson 11 experiments at two bounds. Exact hashes and provenance are in verification-results.json and lesson-11-agent-orchestration/results/tlc.json.

## Automated checking

[Model-checking CI](https://github.com/az9713/TLA-learning-lab/actions/workflows/model-checking.yml) runs on main pushes, pull requests and manual dispatch. It:

- Rebuilds both HTML surfaces and rejects uncommitted generated changes.
- Checks source hashes, local links and exact embedded Python source listings.
- Parses all eleven modules with SANY and checks 46 TLC expectations.
- Reruns the independent Lesson 11 Python mirror at both documented bounds.
- Runs Playwright navigation tests in Chromium and Firefox against a local server under the same /TLA-learning-lab/ path as Pages. The tests cover both tabs, arrow-key wrapping, Home/End, Tab/Shift+Tab focus, all eleven course-map links, Next links, Lesson 11/report round trips, model downloads, deep links and browser history, and the no-JavaScript reading fallback.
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

## Maintenance

curriculum.json contains foundational lesson text, models and configurations; theory.json contains their formal arguments. advanced-lessons.json integrates the independently maintained Lesson 11 source and evidence. Reader-facing documentation is HTML.

In a development virtual environment with Node.js and Python available:

    python -m pip install -r requirements-dev.txt
    node scripts/build-course.mjs
    python lesson-11-agent-orchestration/build_html.py
    node scripts/check-site.mjs
    python -m unittest discover -s tests -v

Recheck changed models before replacing a published verification record. Builds label a result verified only when current source and configuration hashes match the recorded evidence. CI retains fresh run evidence as artifacts without rewriting historical records on every run.
