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
            "_struct_keywords.text",
            "_struct.pdbx_descriptor"
        ],
        "Resolution": [
            "_refine_hist.d_res_high",
            "_refine_hist.d_res_low"
        ],
        "Metadata": [
            "_audit_conform.dict_name", 
            "_audit_conform.dict_version",
            "_pdbx_database_status.recvd_initial_deposition_date"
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

def extract_loop_category(data_block, category_name, friendly_title=None, compact=False):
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
    
    # Special case for citation_author and audit_author - make a compact list
    if compact and (category_name == '_citation_author' or category_name == '_audit_author'):
        # Group authors by citation_id for citation_author
        if category_name == '_citation_author':
            authors_by_citation = {}
            # Get column indices from tags
            tags_list = list(table.tags)
            citation_id_idx = tags_list.index('_citation_author.citation_id')
            name_idx = tags_list.index('_citation_author.name')
            
            for row in table:
                citation_id = row[citation_id_idx]
                name = row[name_idx]
                
                if citation_id not in authors_by_citation:
                    authors_by_citation[citation_id] = []
                authors_by_citation[citation_id].append(name)
            
            # Output grouped authors
            for citation_id, authors in authors_by_citation.items():
                lines.append(f"### Citation: {citation_id}")
                lines.append("**Authors**: " + ", ".join(authors))
                lines.append("")
        else:  # audit_author is simpler - just a list of depositors
            author_names = []
            tags_list = list(table.tags)
            name_idx = tags_list.index('_audit_author.name')
            for row in table:
                author_names.append(row[name_idx])
            
            lines.append("**Depositors**: " + ", ".join(author_names))
            lines.append("")
        
        return lines
    
    # Standard processing for other categories or when compact=False
    for row_idx, row in enumerate(table):
        # Add horizontal line between entries
        if row_idx > 0:
            lines.append("\n---\n")
        
        # Start a new entry with indentation
        lines.append("### Entry " + str(row_idx + 1))
        
        # table.tags is a list of tags (column names) for this loop.
        for tag, value in zip(table.tags, row):
            # Skip empty or placeholder values
            if value == "?" or value == "":
                continue
                
            # Format the tag for better readability
            formatted_tag = tag.split(".")[-1].capitalize()
            
            # Add each tag-value pair on a new line with better formatting
            # For DOI fields, wrap in Obsidian-style links
            if formatted_tag == "Pdbx_database_id_doi":
                lines.append(f"**{formatted_tag}**: [[{value}]]")
            else:
                lines.append(f"**{formatted_tag}**: {value}")
        
        # Add extra space after an entry
        lines.append("")
    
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
        '_citation_author': 'Authors',
        '_audit_author': 'Depositors',
        '_exptl': 'Experimental Details',
        '_struct_ref': 'Structural References',
        '_entity': 'Molecular Entities',
        '_pdbx_database_status': 'Database Status',
        '_pdbx_database_related': 'Related Entries'
    }
    
    # Process each category with its friendly title
    for category, title in header_categories.items():
        # Use compact display for author categories
        compact = category in ['_citation_author', '_audit_author']
        cat_lines = extract_loop_category(data_block, category, title, compact)
        if cat_lines:
            markdown_lines.extend(cat_lines)
            markdown_lines.append("\n")

    # Combine all lines into the Markdown content
    markdown_content = "\n".join(markdown_lines)

    # Write the Markdown content to the output file
    with open(output_file, 'w') as f:
        f.write(markdown_content)

    print(f"mmCIF information extracted to {output_file}")

if __name__ == '__main__':
    main()


