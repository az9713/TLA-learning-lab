# TLA+ Learning Lab

Read the guide online: [TLA+ Learning Lab](https://az9713.github.io/tla-plus-learning-lab/).

GitHub Pages deploys from `main` at the repository root. `index.html` opens the guide directly, with a visible link as a fallback.

Open [project-proposal.html](project-proposal.html) in a local web browser after cloning or downloading this repository. GitHub's file view shows source rather than running the interactive page.

The self-contained, offline HTML has two accessible tabs: Tutorial and 10 Beginner Projects. It now contains ten full lessons for academically experienced readers encountering TLA+ for the first time. Each lesson includes objectives, assumptions, state design, a paper exercise, complete source, a deliberate defect, a witness trace, a repair argument, fairness analysis, exercises with hints and worked answers, and an extension.

The theoretical treatment defines states and actions, least-fixed-point reachability, temporal satisfaction, inductive strengthenings, weak/strong fairness, well-founded progress arguments and behavioral refinement. Each of the ten projects has formal definitions, initialization and preservation obligations, an explicit temporal derivation, and a proof exercise. There are forty exercises with worked answers. Mathematical arguments are hand-worked and are distinguished from the thirty finite TLC experiments; no proof-assistant verification is claimed.

There are ten model modules and thirty configurations in `models/`: repaired safety, deliberate invariant failure, and fair progress for each project. All thirty experiments have recorded expected outcomes with TLC 2.19 from the official 1.7.4 tools release. Narrative traces are hand-written pedagogical witnesses. See [verification.html](verification.html) for the complete result record and its limits.

With JavaScript disabled, both guide sections remain readable. All lesson source listings are embedded in the guide, and the relative source links work when the repository is downloaded together. The initial paper exercises require no tooling.

To rerun the model checks using an existing Java runtime and official tools JAR:

```powershell
pwsh -File scripts/check-models.ps1 -TlcJar "PATH_TO/tla2tools.jar"
```

The script writes raw logs and a JSON record to a temporary directory. It downloads and installs nothing. A broken invariant must fail by the expected name; parsing failures are not accepted as counterexamples.

For maintenance, `curriculum.json` contains lesson text, models and configurations; `theory.json` contains the per-project formal arguments. `scripts/guide-template.html` contains the introduction and layout, and `scripts/theory-foundations.html` the shared mathematical chapter. Regenerate with `node scripts/build-course.mjs`, recheck changed models, copy the resulting JSON record to `verification-results.json`, then rebuild and run `node scripts/check-site.mjs`. Results are labeled verified only when both source and configuration hashes match. The HTML is the reader-facing course.
