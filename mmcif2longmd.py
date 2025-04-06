#!/usr/bin/env python3
import sys
import gemmi

def extract_structure_info(data_block):
    """
    Extract basic information about the structure and format as a human-readable paragraph.
    """
    # Collect key information about the structure
    entry_id = data_block.find_value("_entry.id") or "Unknown"
    title = data_block.find_value("_struct.title") or "Unnamed structure"
    descriptor = data_block.find_value("_struct.pdbx_descriptor") or ""
    keywords = data_block.find_value("_struct_keywords.text") or ""
    space_group = data_block.find_value("_symmetry.space_group_name_H-M") or "Unknown"
    
    # Cell dimensions
    length_a = data_block.find_value("_cell.length_a") or "Unknown"
    length_b = data_block.find_value("_cell.length_b") or "Unknown"
    length_c = data_block.find_value("_cell.length_c") or "Unknown"
    angle_alpha = data_block.find_value("_cell.angle_alpha") or "Unknown"
    angle_beta = data_block.find_value("_cell.angle_beta") or "Unknown"
    angle_gamma = data_block.find_value("_cell.angle_gamma") or "Unknown"
    
    # Resolution information
    resolution_high = data_block.find_value("_refine_hist.d_res_high") or "Unknown"
    resolution_low = data_block.find_value("_refine_hist.d_res_low") or "Unknown"
    
    # Deposition date
    dep_date = data_block.find_value("_pdbx_database_status.recvd_initial_deposition_date") or "Unknown"
    
    # Format the structure overview paragraph
    overview = f"# {entry_id}: {title}\n\n"
    overview += f"This structure ({entry_id}) contains {descriptor}. "
    
    if keywords:
        overview += f"It is characterized by the following keywords: {keywords}. "
    
    overview += f"The crystal belongs to the {space_group} space group with unit cell dimensions "
    overview += f"a={length_a}Å, b={length_b}Å, c={length_c}Å, "
    overview += f"α={angle_alpha}°, β={angle_beta}°, γ={angle_gamma}°. "
    
    if resolution_high != "Unknown" and resolution_low != "Unknown":
        overview += f"The structure was determined at a resolution range of {resolution_high}-{resolution_low}Å. "
    
    overview += f"The initial deposition date was {dep_date}.\n\n"
    
    return overview

def extract_authors_and_citation(data_block):
    """
    Extract author and citation information and format as paragraphs.
    """
    paragraphs = []
    
    # Extract depositor information
    author_table = data_block.find_mmcif_category("_audit_author")
    if author_table:
        author_names = []
        tags_list = list(author_table.tags)
        name_idx = tags_list.index('_audit_author.name')
        for row in author_table:
            author_names.append(row[name_idx])
        
        if author_names:
            paragraphs.append("## Depositors\n")
            paragraphs.append(f"This structure was deposited by {', '.join(author_names)}.\n")
    
    # Extract citation information
    citation_table = data_block.find_mmcif_category("_citation")
    citation_author_table = data_block.find_mmcif_category("_citation_author")
    
    if citation_table and citation_author_table:
        # Get all citations
        citations = []
        for citation_row in citation_table:
            citation_dict = {}
            for tag, value in zip(citation_table.tags, citation_row):
                # Skip empty or placeholder values
                if value == "?" or value == "":
                    continue
                tag_name = tag.split(".")[-1]
                citation_dict[tag_name] = value
            
            if citation_dict:
                citations.append(citation_dict)
        
        # Get authors by citation ID
        authors_by_citation = {}
        if "_citation_author.citation_id" in citation_author_table.tags:
            citation_id_idx = list(citation_author_table.tags).index('_citation_author.citation_id')
            name_idx = list(citation_author_table.tags).index('_citation_author.name')
            
            for row in citation_author_table:
                citation_id = row[citation_id_idx]
                name = row[name_idx]
                
                if citation_id not in authors_by_citation:
                    authors_by_citation[citation_id] = []
                authors_by_citation[citation_id].append(name)
        
        # Format citations as paragraphs
        if citations:
            paragraphs.append("## Publications\n")
            
            for citation in citations:
                citation_id = citation.get('id')
                citation_type = citation.get('type', 'Unknown')
                title = citation.get('title', 'Untitled')
                journal = citation.get('journal_abbrev', citation.get('book_title', 'Unknown journal'))
                year = citation.get('year', 'Unknown year')
                volume = citation.get('journal_volume', '')
                page_first = citation.get('page_first', '')
                page_last = citation.get('page_last', '')
                doi = citation.get('pdbx_database_id_doi', '')
                
                # Get authors for this citation
                authors = authors_by_citation.get(citation_id, [])
                author_text = ", ".join(authors) if authors else "Unknown authors"
                
                # Build citation paragraph
                cite_text = f"### {citation_type.capitalize()} Citation\n\n"
                cite_text += f"{author_text}. "
                cite_text += f"\"{title}\". "
                
                if journal and year:
                    cite_text += f"{journal} ({year})"
                    
                    if volume:
                        cite_text += f", {volume}"
                    
                    if page_first:
                        if page_last:
                            cite_text += f", {page_first}-{page_last}"
                        else:
                            cite_text += f", {page_first}"
                
                cite_text += ". "
                
                if doi:
                    cite_text += f"DOI: {doi}. "
                
                paragraphs.append(cite_text + "\n")
    
    return "\n".join(paragraphs)

def extract_experimental_details(data_block):
    """
    Extract experimental details and format as a paragraph.
    """
    # Get experimental table
    exptl_table = data_block.find_mmcif_category("_exptl")
    if not exptl_table:
        return ""
    
    paragraph = "## Experimental Details\n\n"
    
    for row_idx, row in enumerate(exptl_table):
        method = ""
        temp = ""
        details = ""
        
        for tag, value in zip(exptl_table.tags, row):
            if value == "?" or value == "":
                continue
                
            tag_name = tag.split(".")[-1]
            if tag_name == "method":
                method = value
            elif tag_name == "temperature":
                temp = value
            elif tag_name == "details":
                details = value
        
        if method:
            paragraph += f"The structure was determined using {method}. "
        
        if temp:
            paragraph += f"The experiment was conducted at a temperature of {temp}K. "
        
        if details:
            paragraph += f"{details} "
    
    return paragraph + "\n\n"

def extract_entity_info(data_block):
    """
    Extract information about molecular entities and format as a paragraph.
    """
    entity_table = data_block.find_mmcif_category("_entity")
    if not entity_table:
        return ""
    
    paragraph = "## Molecular Entities\n\n"
    paragraph += "This structure contains the following molecular components:\n\n"
    
    for row_idx, row in enumerate(entity_table):
        entity_id = ""
        entity_type = ""
        description = ""
        formula = ""
        
        for tag, value in zip(entity_table.tags, row):
            if value == "?" or value == "":
                continue
                
            tag_name = tag.split(".")[-1]
            if tag_name == "id":
                entity_id = value
            elif tag_name == "type":
                entity_type = value
            elif tag_name == "pdbx_description":
                description = value
            elif tag_name == "formula_weight":
                formula = value
        
        paragraph += f"- Entity {entity_id}: {description} "
        
        if entity_type:
            paragraph += f"(type: {entity_type}) "
        
        if formula:
            paragraph += f"with a molecular weight of {formula}Da"
            
        paragraph += "\n"
    
    return paragraph + "\n"

def extract_related_entries(data_block):
    """
    Extract information about related database entries.
    """
    related_table = data_block.find_mmcif_category("_pdbx_database_related")
    if not related_table:
        return ""
    
    paragraph = "## Related Entries\n\n"
    paragraph += "The following related database entries are available:\n\n"
    
    for row_idx, row in enumerate(related_table):
        db_id = ""
        db_name = ""
        content_type = ""
        details = ""
        
        for tag, value in zip(related_table.tags, row):
            if value == "?" or value == "":
                continue
                
            tag_name = tag.split(".")[-1]
            if tag_name == "db_id":
                db_id = value
            elif tag_name == "db_name":
                db_name = value
            elif tag_name == "content_type":
                content_type = value
            elif tag_name == "details":
                details = value
        
        paragraph += f"- {db_name} entry {db_id} ({content_type})"
        if details:
            paragraph += f": {details}"
        paragraph += "\n"
    
    return paragraph + "\n"

def main():
    if len(sys.argv) < 2:
        print("Usage: python mmcif2longmd.py input_file.cif [output_file.md]")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "output.md"

    # Read the mmCIF file using Gemmi
    cif_doc = gemmi.cif.read_file(input_file)
    data_block = cif_doc.sole_block()

    # Generate the content in paragraph form
    markdown_content = extract_structure_info(data_block)
    markdown_content += extract_authors_and_citation(data_block)
    markdown_content += extract_experimental_details(data_block)
    markdown_content += extract_entity_info(data_block)
    markdown_content += extract_related_entries(data_block)

    # Write the Markdown content to the output file
    with open(output_file, 'w') as f:
        f.write(markdown_content)

    print(f"mmCIF information extracted to {output_file} in paragraph format")

if __name__ == '__main__':
    main()