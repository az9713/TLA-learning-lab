"""Render complete, self-contained HTML for Lessons 12–18."""
from pathlib import Path
import hashlib
import html
import json
import re
import mistune

ROOT = Path(__file__).resolve().parents[1]
META = json.loads((ROOT / "extension-curriculum.json").read_text(encoding="utf-8"))["lessons"]
e = html.escape
hash_file = lambda p: hashlib.sha256(p.read_bytes()).hexdigest().upper()
renderer = mistune.create_markdown(escape=False, plugins=["table"])
css = """html{color-scheme:dark;scroll-behavior:smooth}*{box-sizing:border-box}body{margin:0;background:#10141b;color:#ecf0f6;font:17px/1.7 system-ui,sans-serif}main{max-width:1050px;margin:auto;padding:35px 25px 70px}a{color:#8fe4c3}a:focus-visible,summary:focus-visible{outline:3px solid #ffd18a;outline-offset:4px}h1{font-size:clamp(2rem,5vw,3.4rem);line-height:1.15}h2{border-top:1px solid #344154;padding-top:30px;margin-top:45px;scroll-margin-top:20px}h3{color:#bfe6ff}nav{display:flex;gap:14px;flex-wrap:wrap;margin:22px 0}.note,details{border:1px solid #344154;background:#19212d;border-radius:10px;padding:18px;margin:18px 0}summary{cursor:pointer;color:#8fe4c3;font-weight:bold}pre{overflow:auto;white-space:pre;padding:18px;background:#0c1017;border:1px solid #344154;border-radius:8px;font:14px/1.6 Consolas,monospace}pre code{white-space:pre}code{color:#bfe6ff}.table-wrap{overflow:auto}table{border-collapse:collapse;width:100%;font-size:.9rem}th,td{border:1px solid #344154;padding:10px;text-align:left;vertical-align:top}th{background:#19212d}.small,footer{color:#b6c2d4;font-size:.88rem}li{margin:8px 0}footer{border-top:1px solid #344154;margin-top:40px;padding-top:20px}@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}@media print{body{background:white;color:black}pre,details,th{background:white;color:black}code,a,h3{color:#123}nav{display:none}}"""

def build(lesson, index):
    folder = ROOT / "lessons" / lesson["id"]
    module = folder / (lesson["name"] + ".tla")
    report = json.loads((folder / "verification.json").read_text(encoding="utf-8"))
    if report["modelSha256"] != hash_file(module) or not report["suites"][0]["parser"]["passed"]:
        raise ValueError("Stale model/parser record: " + lesson["id"])
    rows = []
    for suite in report["suites"]:
        for row in suite["cases"]:
            source = folder / (row["case"] + ".cfg")
            effective = re.sub(r"(Limit\s*=\s*)\d+", rf"\g<1>{suite['bounds']['Limit']}", source.read_text(encoding="utf-8"))
            if not (row["passed"] and row["modelSha256"] == hash_file(module)
                    and row["configSha256"] == hash_file(source)
                    and row["effectiveConfigSha256"] == hashlib.sha256(effective.encode()).hexdigest().upper()):
                raise ValueError("Stale configuration record: " + lesson["id"])
            rows.append("<tr>" + "".join("<td>" + e(str(v)) + "</td>" for v in
                        [suite["bounds"]["Limit"], row["case"], row["outcome"], row["distinct"]]) + "</tr>")
    if len(rows) != 8:
        raise ValueError("Expected all eight finite experiments")
    body = renderer((folder / "lesson.md").read_text(encoding="utf-8"))
    headings = []
    def anchor(match):
        slug = "section-" + str(len(headings) + 1)
        headings.append((slug, match[1]))
        return '<h2 id="' + slug + '">' + match[1] + "</h2>"
    body = re.sub(r"<h2>(.*?)</h2>", anchor, body, flags=re.S)
    toc = '<nav aria-label="Lesson contents">' + "".join('<a href="#' + slug + '">' + text + '</a>' for slug,text in headings) + '</nav>'
    previous = ("../../lesson-11-agent-orchestration/lesson.html" if index == 0 else "../" + META[index-1]["id"] + "/lesson.html")
    following = ('<a href="../' + META[index+1]["id"] + '/lesson.html">Next lesson</a>' if index + 1 < len(META) else '<a href="../../project-proposal.html#course-map">Completed course: return to the map</a>')
    nav = '<nav aria-label="Course navigation"><a href="../../project-proposal.html#lesson-' + lesson["id"] + '">Back to all eighteen projects</a><a href="../../verification.html#lesson-' + str(lesson["n"]) + '-verification">Course verification report</a><a href="' + previous + '">Previous lesson</a>' + following + '</nav>'
    lab = '<section id="model-laboratory"><h2>Reproduce the finite experiments</h2><p>Use an existing Java 11+ runtime and the official tools JAR. Run these commands from this lesson directory, replacing TLA_TOOLS_JAR with its path. No installation is needed for the paper exercises.</p><pre><code>' + e("java -cp \"TLA_TOOLS_JAR\" tla2sany.SANY " + module.name + "\n" + "\n".join('java -cp "TLA_TOOLS_JAR" tlc2.TLC -workers 1 -config ' + mode + '.cfg ' + module.name for mode in ["safe","broken","liveness","unfair"])) + '</code></pre>'
    lab += '<p>safe.cfg selects the repair and checks TypeOK and Safety. broken.cfg selects the defect and must violate Safety while remaining type-correct. liveness.cfg uses FairSpec and checks Progress; unfair.cfg checks the same property under Spec and must return a temporal counterexample. Constants remain fixed within each behavior. Default files set Limit = ' + str(lesson["bounds"][0]) + '; for the expanded instance, copy a configuration and set Limit = ' + str(lesson["bounds"][1]) + '.</p>'
    lab += '<p>To rerun all seven lessons at both bounds from the repository root, use the existing checker. It downloads nothing and writes logs to the chosen output folder.</p><pre><code>python scripts/check-extensions.py --jar PATH_TO/tla2tools.jar --output PATH_TO/check-results</code></pre>'
    lab += '<h3>Actual recorded SANY and TLC evidence</h3><p>SANY parsing and semantic analysis passed. All eight expected TLC outcomes matched for these exact source hashes. Recorded at ' + e(report["checkedAtUtc"]) + '; ' + e(report["checker"]) + ', one worker. Deadlock checking enabled; no state constraints or symmetry reduction.</p><div class="table-wrap"><table><thead><tr><th>Limit</th><th>Configuration</th><th>Observed outcome</th><th>Distinct states</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table></div><p class="small">Negative runs stop at a counterexample; their counts are not exhaustive full-graph sizes. These finite instances do not prove arbitrary bounds, real storage semantics, or an implementation refinement. The mathematical derivations above are hand-worked; no proof-assistant validation is claimed. Raw logs are retained in CI artifacts.</p><p>Checker JAR SHA-256: <code>' + e(report["jarSha256"]) + '</code>. <a href="verification.json">Machine-readable evidence and exact source hashes</a>.</p></section>'
    sources = '<section id="source-appendix"><h2>Complete source appendix</h2><p>These are the authoritative source bytes, escaped after Markdown rendering to preserve indentation. Download the whole repository for all relative links, or save this self-contained page for offline reading.</p>'
    for source in [module, *sorted(folder.glob("*.cfg")), folder / "verification.json"]:
        rel = source.name
        sources += '<details class="source" data-source="' + e(rel) + '"><summary>' + e(rel) + '</summary><p><a href="' + e(rel) + '" download>Download source</a></p><pre><code>' + e(source.read_text(encoding="utf-8")) + '</code></pre></details>'
    sources += '</section>'
    resources = '<section id="official-resources"><h2>Official resources and further study</h2><ul><li><a href="https://lamport.azurewebsites.net/tla/book.html">Specifying Systems</a>: behaviors and invariants; chapter 8 for fairness, chapter 10 for composition, and chapter 14 for TLC.</li><li><a href="https://lamport.azurewebsites.net/tla/safety-liveness.pdf">Safety, Liveness, and Fairness</a>: mathematical definitions and their scope.</li><li><a href="https://github.com/tlaplus/tlaplus/blob/master/USE.md">Official TLA+ CLI instructions</a>: SANY and TLC.</li></ul></section>'
    page = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Lesson ' + str(lesson["n"]) + ' | ' + e(lesson["title"]) + ' | TLA+ Learning Lab</title><style>' + css + '</style></head><body><main><div class="small">TLA+ Learning Lab · Advanced course</div>' + nav + toc + body + lab + sources + resources + nav + '<footer>Finite checking, hand-worked proofs, and implementation claims have separate scopes. This page has no scripts, external assets or progress tracking.</footer></main></body></html>'
    (folder / "lesson.html").write_text(page, encoding="utf-8", newline="\n")
    print(lesson["id"] + ": " + str(len(page.encode())) + " bytes; eight verified outcomes")

for index, lesson in enumerate(META):
    build(lesson, index)
