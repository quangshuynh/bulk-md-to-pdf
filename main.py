import argparse
import os
import shutil
from contextlib import closing
from functools import partial
from tempfile import TemporaryDirectory

import markdown2
import pdfkit
from PyPDF2 import PdfMerger

css_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "styles.css")

# MathJax script to enable LaTeX rendering in HTML
mathjax_script = """
<script type="text/javascript" async
    src="https://cdnjs.cloudflare.com/ajax/libs/mathjax/2.7.5/MathJax.js?config=TeX-MML-AM_CHTML">
</script>
"""

def md_to_pdf(md_file, pdf_file, config=None):
    # Convert Markdown to HTML
    with open(md_file, 'r', encoding='utf-8') as f:
        html_content = markdown2.markdown(f.read(), extras=["fenced-code-blocks"])

    # Add MathJax for LaTeX rendering
    full_html = f"<!DOCTYPE html><html><head>{mathjax_script}</head><body>{html_content}</body></html>"

    # Save the HTML to a PDF using configured wkhtmltopdf and apply CSS
    pdfkit.from_string(full_html, pdf_file, configuration=config, css=css_path)

def convert_and_merge_md_files(folder_path, output_pdf, config=None):
    render = md_to_pdf if config is None else partial(md_to_pdf, config=config)
    # Collect all .md files in the folder
    md_files = sorted(
        (f for f in os.listdir(folder_path) if f.endswith('.md')),
        key=lambda name: (name.casefold(), name),
    )

    # Stage on the destination filesystem so the final replace is atomic.
    output_dir = os.path.dirname(os.path.abspath(output_pdf))
    with TemporaryDirectory(dir=output_dir) as workspace:
        staged = os.path.join(workspace, 'merged.pdf')
        with closing(PdfMerger()) as merger:
            for index, md_file in enumerate(md_files):
                pdf_path = os.path.join(workspace, f'{index}.pdf')
                render(os.path.join(folder_path, md_file), pdf_path)
                merger.append(pdf_path)

            with open(staged, 'wb') as stream:
                merger.write(stream)
        os.replace(staged, output_pdf)

    print(f"Merged PDF created at: {output_pdf}")

def main(argv=None):
    parser = argparse.ArgumentParser(description="Merge a folder of Markdown files into one PDF.")
    parser.add_argument("folder", help="folder containing the Markdown files")
    parser.add_argument("output", help="destination PDF file")
    parser.add_argument("--wkhtmltopdf", help="path to wkhtmltopdf (default: search PATH)")
    args = parser.parse_args(argv)

    if not os.path.isdir(args.folder):
        parser.error(f"Input folder does not exist or is not a directory: {args.folder}")
    output_dir = os.path.dirname(os.path.abspath(args.output))
    if not os.path.isdir(output_dir):
        parser.error(f"Create the output folder first: {output_dir}")
    if os.path.isdir(args.output) or not args.output.lower().endswith(".pdf"):
        parser.error(f"Specify a .pdf file for the output: {args.output}")

    executable = shutil.which(args.wkhtmltopdf or "wkhtmltopdf")
    if not executable:
        if args.wkhtmltopdf:
            parser.error(f"Invalid --wkhtmltopdf executable: {args.wkhtmltopdf}")
        parser.error("Install wkhtmltopdf on PATH or specify its executable with --wkhtmltopdf.")
    try:
        config = pdfkit.configuration(wkhtmltopdf=executable)
    except OSError as error:
        parser.error(str(error))
    convert_and_merge_md_files(args.folder, args.output, config=config)

if __name__ == "__main__":
    main()
