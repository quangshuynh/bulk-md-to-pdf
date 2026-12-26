import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PyPDF2 import PdfReader, PdfWriter


class OutputSafetyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / "main.py"
        spec = importlib.util.spec_from_file_location("converter", path)
        cls.converter = importlib.util.module_from_spec(spec)
        with patch("pdfkit.configuration"):
            spec.loader.exec_module(cls.converter)

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.source = self.root / "chapters"
        self.source.mkdir()
        for name in ("intro.md", "notes.md"):
            (self.source / name).write_text("example", encoding="utf-8")
        self.neighbor = self.source / "notes.pdf"
        self.neighbor.write_bytes(b"unrelated PDF")
        self.output = self.root / "report.pdf"
        self.output.write_bytes(b"previous report")

    @staticmethod
    def render(source, destination):
        writer = PdfWriter()
        writer.add_blank_page(width=100 if Path(source).stem == "intro" else 200, height=300)
        with open(destination, "wb") as stream:
            writer.write(stream)

    def check_cleanup(self):
        self.assertEqual(self.neighbor.read_bytes(), b"unrelated PDF")
        self.assertEqual(set(self.root.iterdir()), {self.source, self.output})
        self.assertEqual({p.name for p in self.source.iterdir()},
                         {"intro.md", "notes.md", "notes.pdf"})

    def test_success_keeps_neighbor_and_merges_in_order(self):
        with patch.object(self.converter, "md_to_pdf", self.render):
            self.converter.convert_and_merge_md_files(self.source, str(self.output))
        self.check_cleanup()
        with self.output.open("rb") as stream:
            self.assertEqual([p.mediabox.width for p in PdfReader(stream).pages], [100, 200])

    def test_renderer_failure_cleans_partial_files(self):
        def fail_second(source, destination):
            self.render(source, destination)
            if Path(source).name == "notes.md":
                raise RuntimeError("render failed")

        with patch.object(self.converter, "md_to_pdf", fail_second):
            with self.assertRaisesRegex(RuntimeError, "render failed"):
                self.converter.convert_and_merge_md_files(self.source, str(self.output))
        self.check_cleanup()
        self.assertEqual(self.output.read_bytes(), b"previous report")

    def test_failed_write_closes_merger_and_preserves_previous_output(self):
        def fail_write(destination):
            if hasattr(destination, "write"):
                destination.write(b"partial")
            else:
                Path(destination).write_bytes(b"partial")
            raise OSError("write failed")

        with patch.object(self.converter, "md_to_pdf", self.render), \
             patch.object(self.converter, "PdfMerger") as factory:
            factory.return_value.write.side_effect = fail_write
            with self.assertRaisesRegex(OSError, "write failed"):
                self.converter.convert_and_merge_md_files(self.source, str(self.output))
            factory.return_value.close.assert_called_once_with()
        self.check_cleanup()
        self.assertEqual(self.output.read_bytes(), b"previous report")
