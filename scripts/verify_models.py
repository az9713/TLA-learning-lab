"""Parse every module and check all 102 configured expectations. Standard library only."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "lesson11_checker", ROOT / "lesson-11-agent-orchestration/run_tlc.py")
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jar", type=Path, required=True)
    p.add_argument("--java", default="java")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--timeout", type=int, default=180)
    args = p.parse_args()
    jar, output = args.jar.resolve(), args.output.resolve()
    if not jar.is_file():
        p.error("An existing official tools JAR is required.")
    output.mkdir(parents=True, exist_ok=True)
    lessons = json.loads((ROOT / "curriculum.json").read_text(encoding="utf-8"))["lessons"]
    if len(lessons) != 10:
        raise ValueError("Expected ten foundational modules.")
    parsers, rows = [], []
    for lesson in lessons:
        folder = ROOT / "models" / lesson["id"]
        module = folder / (lesson["name"] + ".tla")
        if {f.stem for f in folder.glob("*.cfg")} != {"safe", "broken", "liveness"}:
            raise ValueError("Unexpected configuration coverage: " + lesson["id"])
        parser = checker.parse_module(jar, args.java, module,
                                      output / lesson["id"], args.timeout)
        parsers.append(dict(project=lesson["id"], **parser))
        for mode in ("safe", "broken", "liveness"):
            cfg = folder / (mode + ".cfg")
            text = cfg.read_text(encoding="utf-8")
            if text != lesson["configs"][mode]:
                raise ValueError("Generated configuration differs: " + str(cfg))
            if "INVARIANT TypeOK" not in text or re.search(r"CHECK_DEADLOCK\s+FALSE|\b(?:ACTION_)?CONSTRAINT\b", text):
                raise ValueError("Required checking contract changed: " + lesson["id"])
            if mode == "liveness" and ("PROPERTY Progress" not in text or "SPECIFICATION FairSpec" not in text):
                raise ValueError("Fair progress check is missing: " + lesson["id"])
            expected = lesson.get("brokenInvariant", lesson["invariant"]) if mode == "broken" else None
            if expected and not re.search(r"\bINVARIANT\s+" + re.escape(expected) + r"\b", text):
                raise ValueError("Expected invariant is not configured: " + lesson["id"])
            if parser["passed"]:
                row = checker.run_case(jar, args.java, module, cfg,
                                       output / lesson["id"] / mode, expected, args.timeout)
            else:
                row = {"passed": False, "outcome": "Not run: SANY failed"}
            rows.append(dict(project=lesson["id"], case=mode, **row))
            print(f"{lesson['id']} {mode}: {row['outcome']}", flush=True)
    suites = [
        checker.run_suite(jar, args.java, output / "lesson11-default", 3, 2, args.timeout),
        checker.run_suite(jar, args.java, output / "lesson11-expanded", 4, 3, args.timeout, False),
    ]
    advanced = checker.make_report(jar, suites)
    (output / "lesson-11-summary.json").write_text(
        json.dumps(advanced, indent=2) + "\n", encoding="utf-8", newline="\n")
    extension_spec = importlib.util.spec_from_file_location("extensions", ROOT / "scripts/check-extensions.py")
    extension_checker = importlib.util.module_from_spec(extension_spec)
    extension_spec.loader.exec_module(extension_checker)
    extensions = extension_checker.check_all(jar, args.java, output / "extensions", args.timeout)
    count = extensions["experimentCount"] + len(rows) + sum(len(s["cases"]) for s in suites)
    passed = (len(parsers) == 10 and all(r["passed"] for r in parsers)
              and all(r["passed"] for r in rows) and checker.report_passed(advanced)
              and extensions["passed"] and count == 102)
    report = {
        "checkedAtUtc": datetime.now(timezone.utc).isoformat(),
        "jarSha256": checker.digest(jar), "workers": 1, "passed": passed,
        "moduleCount": len(parsers) + 8, "experimentCount": count,
        "parsers": parsers, "foundationalCases": rows, "lesson11": advanced, "extensions": extensions,
    }
    (output / "summary.json").write_text(
        json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"{count} expected outcomes; overall {'PASS' if passed else 'FAIL'}", flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
