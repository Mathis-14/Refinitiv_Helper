from markdown_pdf import MarkdownPdf, Section

# 1. Read your existing Markdown content
with open("research_report.md", "r", encoding="utf-8") as f:
    md_content = f.read()

# 2. Initialize the PDF generator
pdf = MarkdownPdf(toc_level=2)

# 3. Define the CSS for professional formatting
# This ensures tables and code blocks look like a technical report
css = """
body { font-family: sans-serif; line-height: 1.5; }
pre { background: #f4f4f4; padding: 10px; border-radius: 5px; }
code { font-family: 'Courier New', monospace; }
table { border-collapse: collapse; width: 100%; margin: 10px 0; }
th, td { border: 1px solid #ccc; padding: 8px; text-align: left; }
th { background-color: #eee; }
"""

# 4. Add the section correctly
# Note: 'user_css' is passed to the MarkdownPdf save/add_section logic properly
pdf.add_section(Section(md_content), user_css=css)

# 5. Save the full report
pdf.save("Refinitiv_Bond_API_Full_Report.pdf")

print("Success: Full report generated at Refinitiv_Bond_API_Full_Report.pdf")