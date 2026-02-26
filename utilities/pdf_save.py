#!/usr/bin/env python3
"""
Markdown-to-PDF converter with no code truncation.

Usage:
    python pdf_save.py <input.md> [output.pdf]

If output.pdf is omitted, it defaults to the input filename with .pdf extension.
"""

import sys
from pathlib import Path
from markdown_pdf import MarkdownPdf, Section


def convert_md_to_pdf(input_path: str, output_path: str | None = None):
    """Convert a Markdown file to PDF without truncating code blocks."""
    input_file = Path(input_path)
    if not input_file.exists():
        print(f"Error: {input_file} not found.")
        sys.exit(1)

    if output_path is None:
        output_path = str(input_file.with_suffix(".pdf"))

    md_content = input_file.read_text(encoding="utf-8")

    pdf = MarkdownPdf(toc_level=2)

    # CSS that prevents code truncation:
    # - white-space: pre-wrap  => wraps long lines instead of clipping
    # - word-wrap: break-word  => breaks very long tokens if needed
    # - overflow-x: visible    => never hides horizontal overflow
    # - page-break-inside: avoid => keeps code blocks together across pages
    # - font-size on pre/code is slightly smaller to fit more per line
    css = """
    @page {
        size: A4;
        margin: 15mm 12mm 15mm 12mm;
    }
    body {
        font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
        font-size: 11px;
        line-height: 1.5;
        color: #222;
    }
    h1 { font-size: 22px; margin-top: 20px; page-break-after: avoid; }
    h2 { font-size: 18px; margin-top: 16px; page-break-after: avoid; }
    h3 { font-size: 15px; margin-top: 12px; page-break-after: avoid; }
    h4 { font-size: 13px; margin-top: 10px; page-break-after: avoid; }

    /* CODE BLOCKS — the critical fix for truncation */
    pre {
        background: #f6f8fa;
        padding: 10px 12px;
        border-radius: 5px;
        border: 1px solid #e1e4e8;
        white-space: pre-wrap;       /* wrap long lines */
        word-wrap: break-word;       /* break long tokens */
        overflow-x: visible;         /* never clip */
        overflow-y: visible;
        font-size: 9.5px;
        line-height: 1.4;
        page-break-inside: avoid;
        max-width: 100%;
    }
    code {
        font-family: 'Courier New', Courier, monospace;
        font-size: 9.5px;
        white-space: pre-wrap;
        word-wrap: break-word;
    }
    /* Inline code */
    p code, li code, td code {
        background: #f0f0f0;
        padding: 1px 4px;
        border-radius: 3px;
        font-size: 10px;
    }

    /* TABLES */
    table {
        border-collapse: collapse;
        width: 100%;
        margin: 8px 0;
        font-size: 10px;
        page-break-inside: avoid;
    }
    th, td {
        border: 1px solid #ccc;
        padding: 5px 8px;
        text-align: left;
        word-wrap: break-word;
        overflow-wrap: break-word;
    }
    th {
        background-color: #f0f0f0;
        font-weight: bold;
    }

    /* BLOCKQUOTES */
    blockquote {
        border-left: 3px solid #dfe2e5;
        padding: 4px 12px;
        margin: 8px 0;
        color: #555;
        font-size: 10.5px;
        page-break-inside: avoid;
    }

    /* LISTS */
    ul, ol {
        padding-left: 20px;
    }
    li {
        margin-bottom: 2px;
    }

    /* HORIZONTAL RULES */
    hr {
        border: none;
        border-top: 1px solid #ddd;
        margin: 16px 0;
    }
    """

    pdf.add_section(Section(md_content), user_css=css)
    pdf.save(output_path)
    print(f"Success: PDF saved to {output_path}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python pdf_save.py <input.md> [output.pdf]")
        sys.exit(1)

    md_input = sys.argv[1]
    pdf_output = sys.argv[2] if len(sys.argv) > 2 else None
    convert_md_to_pdf(md_input, pdf_output)