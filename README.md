# Markdown to Merged PDF Converter

This Python script converts all Markdown (`.md`) files in a specified folder into PDF files and then merges them into a single PDF. This is especially useful for organizing notes, combining documentation, or preparing project reports.

## Features

- **Converts Markdown files to PDF**: Each `.md` file in the folder is converted to a PDF.
- **Merges PDFs**: Combines all individual PDFs into a single merged PDF file.
- **Safe output**: Keeps intermediate PDFs in a temporary folder and replaces the requested output only after a successful merge.

## Requirements

- Python 3.x
- Libraries:
  - `markdown2` - for converting Markdown to HTML.
  - `pdfkit` - for converting HTML to PDF.
  - `PyPDF2` - for merging PDF files.
- [wkhtmltopdf](https://wkhtmltopdf.org/downloads.html) - an external tool that `pdfkit` uses for HTML-to-PDF conversion.

## Installation

1. **Install the required Python libraries**:

    ```bash
    pip install markdown2 pdfkit PyPDF2
    ```

2. **Install wkhtmltopdf**:
   - Download `wkhtmltopdf` from the official website: [https://wkhtmltopdf.org/downloads.html](https://wkhtmltopdf.org/downloads.html)
   - Follow the installation instructions for your OS.
   - Add the executable to your `PATH` or pass its location with `--wkhtmltopdf`.

## Usage

Pass the input folder and the merged PDF filename. Quote paths containing spaces.

```bash
python main.py "Course notes" "Merged notes.pdf"
```

If wkhtmltopdf is outside your `PATH`, supply the executable explicitly:

```bash
python main.py "Course notes" "Merged notes.pdf" --wkhtmltopdf "Local tools/bin/wkhtmltopdf"
```

On Windows, include the `.exe` extension. The input and output folders must
already exist. The converter replaces the requested PDF only after a
successful merge and leaves other PDFs alone. Run `python main.py --help`
to see all arguments.

## Troubleshooting

- **Missing wkhtmltopdf**:
  Check that `--wkhtmltopdf` points to the executable file, not its folder.
- **Permission Errors**:
  Check that you have the necessary permissions for the folder where PDFs are saved.

## Example

If your folder contains:
- `notes1.md`
- `notes2.md`
- `summary.md`

Running this script will create a single PDF named `merged_output.pdf` that combines the content of these Markdown files.

## Chapter ordering

Inputs are sorted by case-folded filename, with the original filename breaking
ties. Use zero-padded prefixes such as `01-intro.md`, `02-body.md`, and
`10-end.md` to make chapter order explicit on every filesystem. Non-Markdown
files are ignored. Sorting does not depend on directory enumeration order.

Run the tests with `python -m unittest discover -s tests -v`
after installing the Python libraries above. Tests use temporary directories and
stub the renderer. They do not require wkhtmltopdf.
