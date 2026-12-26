import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "config/codex/plugins/ryo-workflows/skills/creating-arxiv-diff-pdfs/scripts/verify_diff_pdf.py"


def load_verifier():
    spec = importlib.util.spec_from_file_location("verify_diff_pdf", SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load verifier module")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class VerifierUnitTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(
            SCRIPT.is_file(),
            "verify_diff_pdf.py does not exist",
        )
        self.verifier = load_verifier()

    def test_parse_pdfinfo_returns_positive_page_count(self):
        self.assertEqual(self.verifier.parse_pdfinfo("Title: x\nPages: 77\n"), 77)

    def test_parse_pdfinfo_rejects_missing_or_zero_pages(self):
        for text in ("Title: x\n", "Pages: 0\n"):
            with self.subTest(text=text):
                with self.assertRaises(self.verifier.VerificationError):
                    self.verifier.parse_pdfinfo(text)

    def test_inspection_pages_cover_first_middle_last(self):
        self.assertEqual(self.verifier.inspection_pages(77), [1, 39, 77])
        self.assertEqual(self.verifier.inspection_pages(46), [1, 23, 46])
        self.assertEqual(self.verifier.inspection_pages(1), [1])


    def test_classify_log_separates_fatal_and_expected_duplicate_warnings(self):
        self.assertTrue(hasattr(self.verifier, "classify_log"), "classify_log not implemented")
        text = (
            "! LaTeX Error: Broken.\n"
            "Package natbib Warning: Citation x multiply defined.\n"
            "LaTeX Warning: Label LastBibItem multiply defined.\n"
        )
        errors, warnings = self.verifier.classify_log(text)
        self.assertTrue(any("LaTeX Error" in item for item in errors))
        self.assertEqual(len(warnings), 2)

    def test_classify_log_fails_unresolved_summaries_but_not_duplicate_summary(self):
        self.assertTrue(hasattr(self.verifier, "classify_log"), "classify_log not implemented")
        errors, warnings = self.verifier.classify_log(
            "LaTeX Warning: There were undefined references.\n"
            "Package natbib Warning: There were multiply defined citations.\n"
        )
        self.assertEqual(len(errors), 1)
        self.assertEqual(len(warnings), 1)

    def test_classify_log_reconstructs_wrapped_unresolved_warnings(self):
        cases = {
            "reference": "LaTeX Warning: Reference `eq:sufficiently-long-reference-to-wrap-across-the-phy\n"
                         "sical-log-boundary-12345' on page 1 undefined on input line 3.\n",
            "natbib": "Package natbib Warning: Citation `sample-entry-for-the-test' on page 2 undefi\n"
                      "ned on input line 47.\n",
            "dotted-key": "LaTeX Warning: Citation `author.2026.some.long.title.that.wraps.at.a.\n"
                          "period' on page 3 undefined on input line 28.\n",
        }
        for name, text in cases.items():
            with self.subTest(case=name):
                errors, warnings = self.verifier.classify_log(text)
                self.assertEqual(errors, [text.replace("\n", "")])
                self.assertEqual(warnings, [])

    def test_only_unresolved_diagnostics_fail_among_similar_text(self):
        errors, warnings = self.verifier.classify_log(
            "Body text: Reference to undefined on input line 6.\n"
            "LaTeX Warning: Reference `old' on page 2 multiply defined.\n"
            "Package natbib Warning: Citation `undefined' multiply defined.\n"
            "LaTeX Warning: Citation `new' has changed.\n"
            "Some unrelated value is undefined on input line 7.\n"
            "LaTeX Warning: Reference `new' has changed\n"
            "Some unrelated value is undefined on input line 8.\n"
            "LaTeX Font Warning: Font shape `OT1/example' undefined\n"
        )
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 2)



class VerifierCliTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(SCRIPT.is_file(), "verify_diff_pdf.py does not exist")
        self.verifier = load_verifier()

    @staticmethod
    def write_tool(directory: Path, name: str, body: str) -> None:
        path = directory / name
        path.write_text("#!/usr/bin/python3\n" + body, encoding="utf-8")
        path.chmod(0o755)

    def make_fake_tools(self, directory: Path) -> None:
        self.write_tool(directory, "pdfinfo", 'print("Pages: 7")\n')
        self.write_tool(
            directory,
            "qpdf",
            'print("No syntax or stream encoding errors found")\n',
        )
        self.write_tool(
            directory,
            "pdftoppm",
            "import pathlib, sys\n"
            "pathlib.Path(sys.argv[-1] + '.png').write_bytes(b'png')\n",
        )

    def test_cli_writes_success_report_and_three_images(self):
        self.assertTrue(hasattr(self.verifier, "main"), "main not implemented")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            tool_dir = root / "tools"
            tool_dir.mkdir()
            self.make_fake_tools(tool_dir)
            pdf = root / "candidate.pdf"
            log = root / "candidate.log"
            output_dir = root / "verification"
            pdf.write_bytes(b"pdf")
            log.write_text("Output written on candidate.pdf (7 pages).\n", encoding="utf-8")

            exit_code = self.verifier.main(
                ["--pdf", str(pdf), "--log", str(log), "--output-dir", str(output_dir)],
                env={"PATH": f"{tool_dir}{os.pathsep}{os.environ['PATH']}"},
            )

            self.assertEqual(exit_code, 0)
            report = json.loads((output_dir / "verification.json").read_text())
            self.assertEqual(report["page_count"], 7)
            self.assertEqual(report["inspection_pages"], [1, 4, 7])
            self.assertEqual(len(report["rendered_images"]), 3)
            self.assertEqual(report["errors"], [])

    def test_cli_reports_missing_pdf(self):
        self.assertTrue(hasattr(self.verifier, "main"), "main not implemented")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            log = root / "candidate.log"
            log.write_text("clean\n", encoding="utf-8")
            output_dir = root / "verification"
            exit_code = self.verifier.main(
                ["--pdf", str(root / "missing.pdf"), "--log", str(log), "--output-dir", str(output_dir)]
            )
            self.assertNotEqual(exit_code, 0)
            report = json.loads((output_dir / "verification.json").read_text())
            self.assertTrue(any("PDF file not found" in item for item in report["errors"]))

    def test_cli_reports_missing_external_commands(self):
        self.assertTrue(hasattr(self.verifier, "main"), "main not implemented")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            pdf = root / "candidate.pdf"
            log = root / "candidate.log"
            output_dir = root / "verification"
            pdf.write_bytes(b"pdf")
            log.write_text("Output written on candidate.pdf (7 pages).\n", encoding="utf-8")
            exit_code = self.verifier.main(
                ["--pdf", str(pdf), "--log", str(log), "--output-dir", str(output_dir)],
                env={"PATH": ""},
            )
            self.assertNotEqual(exit_code, 0)
            report = json.loads((output_dir / "verification.json").read_text())
            self.assertTrue(any("required command not found" in item for item in report["errors"]))

    def test_cli_reports_fatal_log(self):
        self.assertTrue(hasattr(self.verifier, "main"), "main not implemented")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            pdf = root / "candidate.pdf"
            log = root / "candidate.log"
            output_dir = root / "verification"
            pdf.write_bytes(b"pdf")
            log.write_text("! LaTeX Error: Broken.\n", encoding="utf-8")
            exit_code = self.verifier.main(
                ["--pdf", str(pdf), "--log", str(log), "--output-dir", str(output_dir)]
            )
            self.assertNotEqual(exit_code, 0)
            report = json.loads((output_dir / "verification.json").read_text())
            self.assertTrue(any("LaTeX Error" in item for item in report["errors"]))

    def test_cli_rejects_unfinished_or_inconsistent_build_logs(self):
        cases = {
            "unfinished": "[1] [2]\n",
            "tex-error": "! Undefined control sequence.\nOutput written on candidate.pdf (7 pages).\n",
            "file-line-error": "./candidate.tex:12: Undefined control sequence.\nOutput written on candidate.pdf (7 pages).\n",
            "page-mismatch": "Output written on candidate.pdf (77 pages).\n",
            "citation": "LaTeX Warning: Citation `one' on page 1 undefined on input line 3.\n\n"
                        "Output written on candidate.pdf (7 pages).\n",
        }
        for name, content in cases.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                tools = root / "tools"
                tools.mkdir()
                self.make_fake_tools(tools)
                pdf = root / "candidate.pdf"
                pdf.write_bytes(b"pdf")
                log = root / "candidate.log"
                log.write_text(content, encoding="utf-8")
                output = root / "verification"

                result = self.verifier.main(
                    ["--pdf", str(pdf), "--log", str(log), "--output-dir", str(output)],
                    env={"PATH": str(tools)},
                )

                self.assertNotEqual(result, 0)
                report = json.loads((output / "verification.json").read_text())
                if name == "citation":
                    self.assertEqual(report["checks"]["log"]["fatal_count"], 1)
                    self.assertEqual(report["errors"], [content.splitlines()[0]])
                else:
                    self.assertTrue(report["errors"])
                self.assertEqual(report["rendered_images"], [])

    def test_cli_accepts_wrapped_and_single_page_completion_summaries(self):
        cases = (
            (7, 'Output written on "long filename\nwith spaces.pdf" (7 pages,\n 12345 bytes).\n'),
            (1, "Output written on candidate.pdf (1 page, 123 bytes).\n"),
        )
        for pages, content in cases:
            with self.subTest(pages=pages), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                tools = root / "tools"
                tools.mkdir()
                self.make_fake_tools(tools)
                self.write_tool(tools, "pdfinfo", f'print("Pages: {pages}")\n')
                pdf = root / "candidate.pdf"
                pdf.write_bytes(b"pdf")
                log = root / "candidate.log"
                log.write_text(content, encoding="utf-8")
                output = root / "verification"

                result = self.verifier.main(
                    ["--pdf", str(pdf), "--log", str(log), "--output-dir", str(output)],
                    env={"PATH": str(tools)},
                )

                self.assertEqual(result, 0)
                report = json.loads((output / "verification.json").read_text())
                self.assertEqual(report["checks"]["log"]["page_count"], pages)

    def test_cli_preserves_reviewable_log_and_structural_warnings(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            tools = root / "tools"
            tools.mkdir()
            self.make_fake_tools(tools)
            self.write_tool(tools, "qpdf", 'print("warning"); raise SystemExit(3)\n')
            pdf = root / "candidate.pdf"
            pdf.write_bytes(b"pdf")
            log = root / "candidate.log"
            log.write_text(
                "LaTeX Warning: Label old multiply defined.\n"
                "Output written on candidate.pdf (7 pages).\n",
                encoding="utf-8",
            )
            output = root / "verification"

            result = self.verifier.main(
                ["--pdf", str(pdf), "--log", str(log), "--output-dir", str(output)],
                env={"PATH": str(tools)},
            )

            self.assertEqual(result, 0)
            report = json.loads((output / "verification.json").read_text())
            self.assertEqual(len(report["warnings"]), 2)
            self.assertEqual(report["errors"], [])
if __name__ == "__main__":
    unittest.main()
