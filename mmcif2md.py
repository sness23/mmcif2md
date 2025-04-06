#!/usr/bin/env python3
import sys
import gemmi

def extract_non_loop_items(data_block):
    """
    Extract non-loop (stand-alone) items from the data block.
    """
    lines = []
    lines.append("## Non-loop Items\n")
    
    # Get common non-loop items
    non_loop_tags = [
        "_entry.id", 
        "_audit_conform.dict_name", 
        "_audit_conform.dict_version",
        "_cell.length_a", 
        "_cell.length_b", 
        "_cell.length_c",
        "_cell.angle_alpha", 
        "_cell.angle_beta", 
        "_cell.angle_gamma",
        "_symmetry.space_group_name_H-M",
        "_struct.title",
        "_struct_keywords.text"
    ]
    
    # Extract values for these tags
    for tag in non_loop_tags:
        value = data_block.find_value(tag)
        if value:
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
        print("Usage: python mmcif2md.py input_file.cif [output_file.md]")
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
    header_loop_categories = ['_database_2', '_citation', '_exptl', '_struct_ref', '_entity']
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


