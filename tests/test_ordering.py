import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, call, patch


class ChapterOrderingTests(unittest.TestCase):
    def test_shuffled_listings_produce_the_same_conversion_and_merge_order(self):
        location = Path(__file__).resolve().parents[1] / "main.py"
        spec = importlib.util.spec_from_file_location("converter", location)
        converter = importlib.util.module_from_spec(spec)
        with patch("pdfkit.configuration"):
            spec.loader.exec_module(converter)
        chapters = ["01-intro.md", "02-body.md", "10-end.md"]
        for listing in (["10-end.md", "notes.txt", "01-intro.md", "02-body.md"],
                        ["02-body.md", "01-intro.md", "notes.txt", "10-end.md"]):
            with self.subTest(listing=listing):
                merger = Mock()
                with tempfile.TemporaryDirectory() as folder, \
                     patch.object(converter.os, "listdir", return_value=listing), \
                     patch.object(converter, "md_to_pdf") as render, \
                     patch.object(converter, "PdfMerger", return_value=merger):
                    output = Path(folder) / "merged.pdf"
                    converter.convert_and_merge_md_files("chapters", output)
                    self.assertTrue(output.is_file())
                expected = [str(Path("chapters") / name) for name in chapters]
                self.assertEqual([item.args[0] for item in render.call_args_list], expected)
                self.assertEqual(merger.append.call_args_list,
                                 [call(item.args[1]) for item in render.call_args_list])
                merger.write.assert_called_once()
                merger.close.assert_called_once_with()

    def test_case_folded_names_have_an_original_spelling_tie_breaker(self):
        location = Path(__file__).resolve().parents[1] / "main.py"
        spec = importlib.util.spec_from_file_location("converter", location)
        converter = importlib.util.module_from_spec(spec)
        with patch("pdfkit.configuration"):
            spec.loader.exec_module(converter)
        with tempfile.TemporaryDirectory() as folder, \
             patch.object(converter.os, "listdir", return_value=["a.md", "A.md"]), \
             patch.object(converter, "md_to_pdf") as render, \
             patch.object(converter, "PdfMerger"):
            converter.convert_and_merge_md_files("chapters", Path(folder) / "merged.pdf")
        self.assertEqual([Path(item.args[0]).name for item in render.call_args_list], ["A.md", "a.md"])
        self.assertEqual(len({item.args[1].casefold() for item in render.call_args_list}), 2)
