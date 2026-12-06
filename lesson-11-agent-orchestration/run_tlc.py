"""Run SANY and TLC with strict expected outcomes. Python 3.10+, Java 11+."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
CASES = {
    "safe": None, "live": None, "broken-stale": "NoStale",
    "broken-gate": "RevisionGate", "broken-dup": "AtMostOne",
    "unfair": "temporal:Progress", "success": None,
    "overclaim": "temporal:Success",
}

def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()

def validate_config(name, text):
    """A missing property must never turn an intended check into a green run."""
    mode = {"broken-stale": "stale", "broken-gate": "gate",
            "broken-dup": "dup", "success": "nofault"}.get(name, "ok")
    spec = "FairSpec" if name in {"live", "success", "overclaim"} else "Spec"
    prop = {"live": "Progress", "unfair": "Progress",
            "success": "Success", "overclaim": "Success"}.get(name)
    invariant = CASES[name] if name.startswith("broken-") else "Safety"
    def values(keyword):
        return [line.strip().split(None, 1)[1].strip() for line in text.splitlines()
                if line.strip().startswith(keyword + " ")]
    if values("SPECIFICATION") != [spec]:
        raise ValueError(f"{name}: expected SPECIFICATION {spec}")
    if set(values("INVARIANT")) != {"TypeOK", invariant}:
        raise ValueError(f"{name}: missing or unexpected invariant")
    if values("PROPERTY") != ([prop] if prop else []):
        raise ValueError(f"{name}: missing or unexpected temporal property")
    if not re.search(r'Mode\s*=\s*"' + mode + r'"', text):
        raise ValueError(f"{name}: incorrect fault mode")
    if re.search(r"CHECK_DEADLOCK\s+FALSE|(?:^|\n)\s*(?:CONSTRAINT|ACTION_CONSTRAINT)\b", text):
        raise ValueError(f"{name}: deadlock suppression or state pruning is forbidden")


def execute(command, cwd, timeout):
    try:
        p = subprocess.run(
            command, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace", timeout=timeout,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        return p.returncode, p.stdout
    except subprocess.TimeoutExpired as exc:
        output = exc.stdout or b""
        if isinstance(output, bytes):
            output = output.decode("utf-8", errors="replace")
        return None, output + "\nRUNNER TIMEOUT\n"
    except OSError as exc:
        return None, "RUNNER LAUNCH ERROR: " + str(exc)

def parse_module(jar: Path, java: str, module: Path, output: Path, timeout=180):
    output.mkdir(parents=True, exist_ok=True)
    rc, text = execute(
        [java, "-cp", str(jar), "tla2sany.SANY", module.name],
        module.parent, timeout,
    )
    (output / "sany.log").write_text(text, encoding="utf-8", newline="\n")
    bad = re.search(
        r"\*\*\*\s*(?:Errors|Fatal errors)|Parsing or semantic analysis failed|"
        r"(?:Lexical|Parse|Semantic) error", text, re.I,
    )
    passed = rc == 0 and f"Semantic processing of module {module.stem}" in text and not bad
    return {
        "passed": bool(passed), "exitCode": rc,
        "modelSha256": digest(module),
        "outcome": "Parsed and semantically analyzed" if passed else "SANY failed",
    }

def run_case(jar: Path, java: str, module: Path, config: Path,
             output: Path, expected=None, timeout=180):
    output.mkdir(parents=True, exist_ok=True)
    metadata = output / "states"
    rc, text = execute(
        [java, "-XX:+UseParallelGC", "-cp", str(jar), "tlc2.TLC",
         "-workers", "1", "-config", str(config.resolve()),
         "-metadir", str(metadata.resolve()), module.name],
        module.parent, timeout,
    )
    (output / "tlc.log").write_text(text, encoding="utf-8", newline="\n")
    if expected is None:
        passed = rc == 0 and "Model checking completed. No error has been found." in text
        outcome = "Completed without errors" if passed else "Unexpected failure"
    elif expected.startswith("temporal:"):
        passed = rc == 13 and bool(re.search(r"Temporal propert(?:y|ies).*violat", text, re.I))
        outcome = "Expected temporal violation: " + expected.split(":", 1)[1]
    else:
        passed = rc == 12 and bool(re.search(
            r"Invariant\s+" + re.escape(expected) + r"\s+is violated", text))
        passed = passed and "Invariant TypeOK is violated" not in text
        outcome = "Expected invariant violation: " + expected
    stats = re.search(r"([\d,]+) states generated, ([\d,]+) distinct states found", text)
    return {
        "passed": bool(passed), "expected": expected or "pass", "exitCode": rc,
        "outcome": outcome if passed else "Unexpected or unclassified outcome",
        "generated": stats[1] if stats else None,
        "distinct": stats[2] if stats else None,
        "modelSha256": digest(module), "effectiveConfigSha256": digest(config),
    }

def run_suite(jar: Path, java: str, output: Path, attempts=3, sends=2,
              timeout=180, include_parser=True):
    module = ROOT / "models" / "AgentOrchestration.tla"
    configs = {p.stem for p in module.parent.glob("*.cfg")}
    if configs != set(CASES):
        raise ValueError(f"Configuration coverage mismatch: {configs ^ set(CASES)}")
    parser = parse_module(jar, java, module, output, timeout) if include_parser else None
    rows = []
    for name, expected in CASES.items():
        source = module.parent / (name + ".cfg")
        original = source.read_text(encoding="utf-8")
        validate_config(name, original)
        effective = re.sub(r"(MaxAttempts\s*=\s*)\d+", rf"\g<1>{attempts}", original)
        effective = re.sub(r"(MaxSends\s*=\s*)\d+", rf"\g<1>{sends}", effective)
        cfg = output / "configs" / source.name
        cfg.parent.mkdir(parents=True, exist_ok=True)
        cfg.write_text(effective, encoding="utf-8", newline="\n")
        if parser is not None and not parser["passed"]:
            row = {"passed": False, "outcome": "Not run: SANY failed"}
        else:
            row = run_case(jar, java, module, cfg, output / name, expected, timeout)
        row.update(case=name, configSha256=digest(source))
        rows.append(row)
        print(f"Lesson 11 {attempts}/{sends} {name}: {row['outcome']}", flush=True)
    return {
        "bounds": {"attempts": attempts, "sends": sends, "workers": ["A", "B"]},
        "parser": parser, "cases": rows,
    }

def make_report(jar: Path, suites):
    return {
        "checkedAtUtc": datetime.now(timezone.utc).isoformat(),
        "checker": "TLC 2.19 (official TLA+ tools release 1.7.4)",
        "jarSha256": digest(jar), "workers": 1,
        "modelSha256": digest(ROOT / "models" / "AgentOrchestration.tla"),
        "suites": suites,
    }

def report_passed(report):
    return bool(report["suites"]) and all(
        (s["parser"] is None or s["parser"]["passed"])
        and all(r["passed"] for r in s["cases"])
        for s in report["suites"]
    )

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("jar", type=Path)
    p.add_argument("--java", default="java")
    p.add_argument("--timeout", type=int, default=180)
    p.add_argument("--attempts", type=int, default=3)
    p.add_argument("--sends", type=int, default=2)
    p.add_argument("--expanded", action="store_true", help="Also check 4 attempts / 3 sends.")
    p.add_argument("--output-dir", type=Path, default=ROOT / "results" / "tlc")
    p.add_argument("--report", type=Path)
    a = p.parse_args()
    if not a.jar.is_file() or min(a.attempts, a.sends) < 1:
        p.error("An existing tools JAR and positive bounds are required.")
    jar, output = a.jar.resolve(), a.output_dir.resolve()
    suites = [run_suite(jar, a.java, output / "default", a.attempts, a.sends, a.timeout)]
    if a.expanded:
        suites.append(run_suite(jar, a.java, output / "expanded", 4, 3, a.timeout, False))
    report = make_report(jar, suites)
    destination = a.report or (output / "summary.json")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    return 0 if report_passed(report) else 1

if __name__ == "__main__":
    sys.exit(main())
