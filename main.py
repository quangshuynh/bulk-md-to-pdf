import os
from contextlib import closing
from tempfile import TemporaryDirectory

import markdown2
import pdfkit
from PyPDF2 import PdfMerger

# path to wkhtmltopdf executable
path_wkhtmltopdf = "C:/Program Files/wkhtmltopdf/bin/wkhtmltopdf.exe"
config = pdfkit.configuration(wkhtmltopdf=path_wkhtmltopdf)

# path to CSS file
css_path = "styles.css"

# MathJax script to enable LaTeX rendering in HTML
mathjax_script = """
<script type="text/javascript" async
    src="https://cdnjs.cloudflare.com/ajax/libs/mathjax/2.7.5/MathJax.js?config=TeX-MML-AM_CHTML">
</script>
"""

def md_to_pdf(md_file, pdf_file):
    # Convert Markdown to HTML
    with open(md_file, 'r', encoding='utf-8') as f:
        html_content = markdown2.markdown(f.read(), extras=["fenced-code-blocks"])

    # Add MathJax for LaTeX rendering
    full_html = f"<!DOCTYPE html><html><head>{mathjax_script}</head><body>{html_content}</body></html>"

    # Save the HTML to a PDF using configured wkhtmltopdf and apply CSS
    pdfkit.from_string(full_html, pdf_file, configuration=config, css=css_path)

def convert_and_merge_md_files(folder_path, output_pdf):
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
                md_to_pdf(os.path.join(folder_path, md_file), pdf_path)
                merger.append(pdf_path)

            with open(staged, 'wb') as stream:
                merger.write(stream)
        os.replace(staged, output_pdf)

    print(f"Merged PDF created at: {output_pdf}")

def main():
    folder_path = 'C:/Users/user/Documents/Obsidian Vault/- Second Year/CSCI 243'  # Replace with your folder path
    output_pdf = 'C:/Users/user/Desktop/output/merged_output.pdf'  # Output merged PDF path
    convert_and_merge_md_files(folder_path, output_pdf)

if __name__ == "__main__":
    main()
