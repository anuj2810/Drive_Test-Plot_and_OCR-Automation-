import re
from docx import Document

def parse_arrow_format_text(text_block):
    """
    Extracts (count, percent) from lines like:
    [-105,-95) → (124) (10.04%)
    Returns: [(None, '124', '10.04%'), ...]
    """
    pattern = r"→\s*\((\d+)\)\s*\(([\d.]+)%\)"
    matches = re.findall(pattern, text_block)
    return [(None, count, percent ) for count, percent in matches]

def update_values_using_placeholders(docx_path, output_path, all_plot_texts):
    # ✅ Define placeholder prefixes
    placeholder_prefix = {
        "rsrp": "RSRP",
        "rsrq": "RSRQ",
        "sinr": "SINR",
        "throughput": "DL"
    }

    # ✅ Parse the input text into list of (None, count, percent)
    all_plot_values = {
        plot_type: parse_arrow_format_text(text_block)
        for plot_type, text_block in all_plot_texts.items()
    }

    def replace_placeholders_in_text(text, plot_type, values):
        prefix = placeholder_prefix.get(plot_type, plot_type.upper())
        for idx, (_, count, percent) in enumerate(values, 1):
            text = text.replace(f"{{{prefix}_RANGE_{idx}_COUNT}}", count)
            text = text.replace(f"{{{prefix}_RANGE_{idx}_PERCENT}}", percent)
        return text

    # ✅ Open the Word document
    doc = Document(docx_path)

    # ✅ Replace in paragraphs
    for para in doc.paragraphs:
        original = para.text
        modified = original
        for plot_type, values in all_plot_values.items():
            modified = replace_placeholders_in_text(modified, plot_type, values)
        if modified != original:
            para.clear()
            para.add_run(modified)

    # ✅ Replace in tables
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    original = para.text
                    modified = original
                    for plot_type, values in all_plot_values.items():
                        modified = replace_placeholders_in_text(modified, plot_type, values)
                    if modified != original:
                        para.clear()
                        para.add_run(modified)

    doc.save(output_path)
    print(f"✅ Placeholders updated and saved ")
