"""Regression checks for counterexample classification and published source fidelity."""
from html.parser import HTMLParser
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
LESSON = ROOT / "lesson-11-agent-orchestration"
spec = importlib.util.spec_from_file_location("runner", LESSON / "run_tlc.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class SourceListings(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.sources = {}
        self.links = []
        self.source = None
        self.in_code = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "details" and "data-source" in attrs:
            self.source = attrs["data-source"]
            self.sources[self.source] = ""
        if tag == "code" and self.source:
            self.in_code = True
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])

    def handle_endtag(self, tag):
        if tag == "code":
            self.in_code = False
        if tag == "details":
            self.source = None

    def handle_data(self, data):
        if self.in_code:
            self.sources[self.source] += data


class PublishedLessonTests(unittest.TestCase):
    def test_embedded_sources_are_exact_and_python_compiles(self):
        parser = SourceListings()
        parser.feed((LESSON / "lesson.html").read_text(encoding="utf-8"))
        self.assertEqual(len(parser.sources), 15)
        for relative, embedded in parser.sources.items():
            with self.subTest(source=relative):
                self.assertEqual(embedded, (LESSON / relative).read_text(encoding="utf-8"))
                if relative.endswith(".py"):
                    compile(embedded, relative, "exec")

    def test_local_lesson_links_exist_and_no_external_assets(self):
        page = (LESSON / "lesson.html").read_text(encoding="utf-8")
        parser = SourceListings()
        parser.feed(page)
        for href in parser.links:
            if not href.startswith(("https:", "http:", "#")):
                self.assertTrue((LESSON / href.split("#")[0]).is_file(), href)
        import re
        self.assertFalse(re.search(r'<(?:img|iframe)\b|<script\b[^>]*\bsrc=|<link\b[^>]*\bhref=', page, re.I))


class ExpectedOutcomeTests(unittest.TestCase):
    def result(self, rc, text, expected):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            module, config = output / "Example.tla", output / "safe.cfg"
            module.write_text("---- MODULE Example ----\n====\n")
            config.write_text("SPECIFICATION Spec\n")
            with patch.object(runner, "execute", return_value=(rc, text)):
                return runner.run_case(Path("unused.jar"), "java", module, config,
                                       output / "case", expected)["passed"]

    def test_named_invariant_requires_exact_name_and_exit_code(self):
        self.assertTrue(self.result(12, "Error: Invariant NoStale is violated.", "NoStale"))
        for rc, text in [(0, "Invariant NoStale is violated."),
                         (12, "Invariant TypeOK is violated."),
                         (12, "Invariant RevisionGate is violated."),
                         (None, "RUNNER TIMEOUT"),
                         (1, "Parsing or semantic analysis failed.")]:
            with self.subTest(rc=rc, text=text):
                self.assertFalse(self.result(rc, text, "NoStale"))

    def test_temporal_violation_requires_temporal_exit_code(self):
        self.assertTrue(self.result(13, "Temporal properties were violated.", "temporal:Progress"))
        self.assertFalse(self.result(12, "Invariant Safety is violated.", "temporal:Progress"))
        self.assertFalse(self.result(None, "Temporal properties were violated.", "temporal:Progress"))

    def test_positive_requires_completion_not_just_exit_zero(self):
        self.assertTrue(self.result(0, "Model checking completed. No error has been found.", None))
        self.assertFalse(self.result(0, "TLC started", None))
        self.assertFalse(self.result(1, "Model checking completed. No error has been found.", None))

    def test_sany_does_not_accept_semantic_error_with_exit_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            module = Path(directory) / "Example.tla"
            module.write_text("---- MODULE Example ----\n====\n")
            with patch.object(runner, "execute", return_value=(
                    0, "Semantic processing of module Example\n*** Errors: 1\n")):
                result = runner.parse_module(Path("unused.jar"), "java", module, Path(directory))
            self.assertFalse(result["passed"])

    def test_missing_property_and_suppressed_deadlock_are_rejected(self):
        text = (LESSON / "models/live.cfg").read_text(encoding="utf-8")
        runner.validate_config("live", text)
        for bad in [text.replace("PROPERTY Progress", ""),
                    text + "\nCHECK_DEADLOCK FALSE\n",
                    text.replace("FairSpec", "Spec"),
                    text + "\nCONSTRAINT Tiny\n"]:
            with self.subTest(config=bad):
                with self.assertRaises(ValueError):
                    runner.validate_config("live", bad)



class ExtensionLessonTests(unittest.TestCase):
    def test_all_seven_lessons_have_exact_embedded_sources_and_working_links(self):
        import json
        import re
        metadata = json.loads((ROOT / "extension-curriculum.json").read_text(encoding="utf-8"))["lessons"]
        self.assertEqual(len(metadata), 7)
        class Document(SourceListings):
            def __init__(self):
                super().__init__()
                self.ids = []
                self.answers = 0
            def handle_starttag(self, tag, attrs):
                super().handle_starttag(tag, attrs)
                values = dict(attrs)
                if "id" in values:
                    self.ids.append(values["id"])
                if tag == "details" and "data-source" not in values:
                    self.answers += 1
        for lesson in metadata:
            with self.subTest(lesson=lesson["id"]):
                folder = ROOT / "lessons" / lesson["id"]
                page = (folder / "lesson.html").read_text(encoding="utf-8")
                document = Document()
                document.feed(page)
                self.assertEqual(document.answers, 4)
                self.assertEqual(len(document.ids), len(set(document.ids)))
                self.assertEqual(len(document.sources), 6)
                for relative, embedded in document.sources.items():
                    self.assertEqual(embedded, (folder / relative).read_text(encoding="utf-8"))
                for href in document.links:
                    if href.startswith(("https:", "http:")):
                        continue
                    file_part, _, anchor = href.partition("#")
                    target = (folder / file_part).resolve() if file_part else folder / "lesson.html"
                    self.assertTrue(target.is_file(), href)
                    if anchor:
                        other = Document()
                        other.feed(target.read_text(encoding="utf-8"))
                        self.assertIn(anchor, other.ids, href)
                self.assertFalse(re.search(r'<(?:img|iframe)\b|<script\b[^>]*\bsrc=|<link\b[^>]*\bhref=', page, re.I))

if __name__ == "__main__":
    unittest.main()
