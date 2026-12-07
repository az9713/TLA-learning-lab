"""SANY/TLC checks for Lessons 12–18, with two finite instances per lesson."""
import argparse
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("checker", ROOT / "lesson-11-agent-orchestration/run_tlc.py")
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)
MODES = {"safe": None, "broken": "Safety", "liveness": None, "unfair": "temporal:Progress"}

def check_all(jar, java, output, timeout=180, publish=False):
    metadata = json.loads((ROOT / "extension-curriculum.json").read_text(encoding="utf-8"))["lessons"]
    reports = []
    for lesson in metadata:
        folder = ROOT / "lessons" / lesson["id"]
        module = folder / (lesson["name"] + ".tla")
        if {p.stem for p in folder.glob("*.cfg")} != set(MODES):
            raise ValueError("Configuration coverage changed: " + lesson["id"])
        parser = checker.parse_module(jar, java, module, output / lesson["id"], timeout)
        suites = []
        for limit in lesson["bounds"]:
            rows = []
            for mode, expected in MODES.items():
                original = folder / (mode + ".cfg")
                text = original.read_text(encoding="utf-8")
                expected_spec = "FairSpec" if mode == "liveness" else "Spec"
                if not all(line in text.splitlines() for line in
                           ["SPECIFICATION " + expected_spec, "INVARIANT TypeOK", "INVARIANT Safety"]):
                    raise ValueError("Missing specification or invariant: " + str(original))
                properties = re.findall(r"^PROPERTY\s+(\w+)\s*$", text, re.M)
                if properties != (["Progress"] if mode in {"liveness", "unfair"} else []):
                    raise ValueError("Temporal checking contract changed: " + str(original))
                if ("Broken = " + ("TRUE" if mode == "broken" else "FALSE")) not in text:
                    raise ValueError("Wrong defect setting: " + str(original))
                if re.search(r"CHECK_DEADLOCK\s+FALSE|\b(?:ACTION_)?CONSTRAINT\b", text):
                    raise ValueError("Deadlock suppression or state pruning is forbidden")
                effective = re.sub(r"(Limit\s*=\s*)\d+", rf"\g<1>{limit}", text)
                cfg = output / lesson["id"] / str(limit) / "configs" / original.name
                cfg.parent.mkdir(parents=True, exist_ok=True)
                cfg.write_text(effective, encoding="utf-8", newline="\n")
                row = checker.run_case(jar, java, module, cfg, cfg.parent.parent / mode, expected, timeout) if parser["passed"] else {"passed": False, "outcome": "SANY failed"}
                row.update(case=mode, configSha256=checker.digest(original))
                rows.append(row)
                print(f"{lesson['id']} Limit={limit} {mode}: {row['outcome']}", flush=True)
            suites.append({"bounds": {"Limit": limit}, "parser": parser if not suites else None, "cases": rows})
        report = {
            "lesson": lesson["id"], "checkedAtUtc": datetime.now(timezone.utc).isoformat(),
            "checker": "TLC 2.19 (official TLA+ tools release 1.7.4)",
            "jarSha256": checker.digest(jar), "workers": 1,
            "modelSha256": checker.digest(module), "suites": suites,
        }
        reports.append(report)
        (output / lesson["id"] / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    passed = len(reports) == 7 and all(checker.report_passed(r) for r in reports)
    if publish and passed:
        for report in reports:
            (ROOT / "lessons" / report["lesson"] / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    return {"passed": passed, "experimentCount": sum(len(s["cases"]) for r in reports for s in r["suites"]), "lessons": reports}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--jar", type=Path, required=True)
    p.add_argument("--java", default="java")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--publish", action="store_true")
    args = p.parse_args()
    report = check_all(args.jar.resolve(), args.java, args.output.resolve(), publish=args.publish)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    return 0 if report["passed"] else 1

if __name__ == "__main__":
    sys.exit(main())
