#!/usr/bin/env python3
import sys
import gemmi

def extract_non_loop_items(data_block):
    """
    Extract non-loop (stand-alone) items from the data block.
    """
    lines = []
    lines.append("## Basic Structure Information\n")
    
    # Organize tags by categories for better presentation
    categories = {
        "Identifiers": [
            "_entry.id"
        ],
        "Cell Dimensions": [
            "_cell.length_a", 
            "_cell.length_b", 
            "_cell.length_c",
            "_cell.angle_alpha", 
            "_cell.angle_beta", 
            "_cell.angle_gamma"
        ],
        "Structure Info": [
            "_symmetry.space_group_name_H-M",
            "_struct.title",
            "_struct_keywords.text"
        ],
        "Metadata": [
            "_audit_conform.dict_name", 
            "_audit_conform.dict_version"
        ]
    }
    
    # Process each category
    for category_name, tags in categories.items():
        # Start a new category section
        has_content = False
        category_lines = []
        category_lines.append(f"\n### {category_name}\n")
        
        for tag in tags:
            value = data_block.find_value(tag)
            if value:
                has_content = True
                # Format tag for better readability
                formatted_tag = tag.split(".")[-1].capitalize()
                category_lines.append(f"**{formatted_tag}**: {value}")
        
        if has_content:
            lines.extend(category_lines)
            lines.append("")  # Add extra space after each category
    
    return lines

def extract_loop_category(data_block, category_name, friendly_title=None):
    """
    Extract all rows from a given header category (loop) and return as Markdown lines.
    """
    lines = []
    # Find the loop (table) for the category; returns None if not found.
    table = data_block.find_mmcif_category(category_name)
    if table is None:
        return lines

    title = friendly_title or f"Category: {category_name}"
    lines.append(f"## {title}\n")
    
    # Each row in the table corresponds to one record.
    for row_idx, row in enumerate(table):
        # Add horizontal line between entries
        if row_idx > 0:
            lines.append("\n---\n")
            
        # Group data in a card-like format
        lines.append("<div class='entry-card'>")
        
        # table.tags is a list of tags (column names) for this loop.
        for tag, value in zip(table.tags, row):
            # Skip empty or placeholder values
            if value == "?" or value == "":
                continue
                
            # Format the tag for better readability
            formatted_tag = tag.split(".")[-1].capitalize()
            
            # Add each tag-value pair on a new line with better formatting
            lines.append(f"**{formatted_tag}**: {value}  ")
        
        lines.append("</div>")
    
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
    
    # Add CSS styling for better rendering
    markdown_lines.append("""<style>
    .entry-card {
        background-color: #f8f9fa;
        border-left: 3px solid #007bff;
        padding: 12px;
        margin-bottom: 15px;
        border-radius: 4px;
    }
    h2 {
        color: #0056b3;
        border-bottom: 1px solid #dee2e6;
        padding-bottom: 8px;
    }
    h3 {
        color: #004085;
        margin-top: 16px;
    }
</style>
""")
    
    # Add title
    structure_id = data_block.find_value("_entry.id") or "Unknown"
    title = data_block.find_value("_struct.title") or input_file
    if len(title) > 100:
        title = title[:97] + "..."
        
    markdown_lines.append(f"# {structure_id}: {title}\n")

    # Extract non-loop items (stand-alone tags)
    markdown_lines.extend(extract_non_loop_items(data_block))
    markdown_lines.append("\n")

    # Define a mapping of category names to user-friendly titles
    header_categories = {
        '_database_2': 'Database References',
        '_citation': 'Citations',
        '_exptl': 'Experimental Details',
        '_struct_ref': 'Structural References',
        '_entity': 'Molecular Entities'
    }
    
    # Process each category with its friendly title
    for category, title in header_categories.items():
        cat_lines = extract_loop_category(data_block, category, title)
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


