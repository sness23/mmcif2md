#!/usr/bin/env python3
import sys
import gemmi

def extract_non_loop_items(data_block):
    """
    Extract non-loop (stand-alone) items from the data block.
    """
    lines = []
    lines.append("## Non-loop Items\n")
    # data_block.items returns a dict of {tag: value}
    for tag, value in data_block.items():
        lines.append(f"- **{tag}**: {value}")
    return lines

def extract_loop_category(data_block, category_name):
    """
    Extract all rows from a given header category (loop) and return as Markdown lines.
    """
    lines = []
    # Find the loop (table) for the category; returns None if not found.
    table = data_block.find_mmcif_category(category_name)
    if table is None:
        return lines

    lines.append(f"## Category: {category_name}\n")
    # Each row in the table corresponds to one record.
    for row in table:
        row_parts = []
        # table.tags is a list of tags (column names) for this loop.
        for tag, value in zip(table.tags, row):
            row_parts.append(f"**{tag}**: {value}")
        # Join key-value pairs with a semicolon
        lines.append(f"- " + "; ".join(row_parts))
    return lines

def main():
    if len(sys.argv) < 2:
        print("Usage: python extract_mmcif_header.py input_file.cif [output_file.md]")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "output.md"

    # Read the mmCIF file using Gemmi
    cif_doc = gemmi.cif.read_file(input_file)
    data_block = cif_doc.sole_block()

    markdown_lines = []
    markdown_lines.append(f"# mmCIF Header Information for {input_file}\n")

    # Extract non-loop items (stand-alone tags)
    markdown_lines.extend(extract_non_loop_items(data_block))
    markdown_lines.append("\n")

    # Define a list of common header loop categories
    header_loop_categories = ['_entry', '_struct', '_citation', '_exptl', '_database_2']
    for category in header_loop_categories:
        cat_lines = extract_loop_category(data_block, category)
        if cat_lines:
            markdown_lines.extend(cat_lines)
            markdown_lines.append("\n")

    # Combine all lines into the Markdown content
    markdown_content = "\n".join(markdown_lines)

    # Write the Markdown content to the output file
    with open(output_file, 'w') as f:
        f.write(markdown_content)

    print(f"Header information extracted to {output_file}")

if __name__ == '__main__':
    main()


