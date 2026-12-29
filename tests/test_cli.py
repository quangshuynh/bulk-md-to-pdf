import io
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import main


class CommandLineTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="course notes ")
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.output = self.folder / "merged notes.pdf"
        self.args = [str(self.folder), str(self.output)]

    def test_help_without_wkhtmltopdf(self):
        with patch.dict(os.environ, PATH=""), redirect_stdout(io.StringIO()), \
             self.assertRaises(SystemExit) as result:
            main.main(["--help"])
        self.assertEqual(result.exception.code, 0)

    def test_explicit_executable_and_spaces_reach_renderer(self):
        executable = self.folder / "local tools" / "wkhtmltopdf.exe"
        executable.parent.mkdir()
        executable.touch(mode=0o755)
        (self.folder / "one.md").write_text("# Chapter")
        with patch("main.pdfkit.from_string") as render, patch("main.PdfMerger"):
            main.main(self.args + ["--wkhtmltopdf", str(executable)])
        render.assert_called_once()
        self.assertEqual(render.call_args.kwargs["configuration"].wkhtmltopdf, str(executable))
        self.assertTrue(self.output.exists())

    def test_searches_path_by_default(self):
        with patch("main.shutil.which", return_value="bin/wkhtmltopdf") as which, \
             patch("main.pdfkit.configuration") as config, \
             patch("main.convert_and_merge_md_files") as convert:
            main.main(self.args)
        which.assert_called_once_with("wkhtmltopdf")
        config.assert_called_once_with(wkhtmltopdf="bin/wkhtmltopdf")
        convert.assert_called_once_with(*self.args, config=config.return_value)

    def test_invalid_paths_fail_before_conversion(self):
        missing = self.folder / "missing"
        for args, message in [
            ([str(missing), str(self.output)], "Input folder"),
            ([str(self.folder), str(missing / "out.pdf")], "output folder"),
            ([str(self.folder), str(self.folder / "source.md")], ".pdf file"),
            (self.args, "--wkhtmltopdf"),
            (self.args + ["--wkhtmltopdf", str(missing)], "--wkhtmltopdf"),
        ]:
            with self.subTest(args=args), patch("main.shutil.which", return_value=None), \
                 patch("main.convert_and_merge_md_files") as convert, \
                 redirect_stderr(io.StringIO()) as errors, self.assertRaises(SystemExit) as result:
                main.main(args)
            self.assertEqual(result.exception.code, 2)
            self.assertIn(message, errors.getvalue())
            convert.assert_not_called()
