import importlib.util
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
                with patch.object(converter.os, "listdir", return_value=listing), \
                     patch.object(converter, "md_to_pdf") as render, \
                     patch.object(converter, "PdfMerger", return_value=merger), \
                     patch.object(converter.os, "remove"):
                    converter.convert_and_merge_md_files("chapters", "merged.pdf")
                expected = [str(Path("chapters") / name) for name in chapters]
                self.assertEqual([item.args[0] for item in render.call_args_list], expected)
                self.assertEqual(merger.append.call_args_list,
                                 [call(str(Path(value).with_suffix(".pdf"))) for value in expected])
                merger.write.assert_called_once_with("merged.pdf")
                merger.close.assert_called_once_with()

    def test_case_folded_names_have_an_original_spelling_tie_breaker(self):
        location = Path(__file__).resolve().parents[1] / "main.py"
        spec = importlib.util.spec_from_file_location("converter", location)
        converter = importlib.util.module_from_spec(spec)
        with patch("pdfkit.configuration"):
            spec.loader.exec_module(converter)
        with patch.object(converter.os, "listdir", return_value=["a.md", "A.md"]), \
             patch.object(converter, "md_to_pdf") as render, \
             patch.object(converter, "PdfMerger"), patch.object(converter.os, "remove"):
            converter.convert_and_merge_md_files("chapters", "merged.pdf")
        self.assertEqual([Path(item.args[0]).name for item in render.call_args_list], ["A.md", "a.md"])
