# mmcif2md

A tool to convert mmCIF structure files to Markdown format.

## Installation

```bash
pip install gemmi
```

## Usage

```bash
python mmcif2md.py input_file.cif [output_file.md]
```

If no output file is specified, the results will be written to `output.md`.

## Features

- Extracts basic structure information (ID, cell dimensions, etc.)
- Organizes data into readable categories
- Converts loop data into clean Markdown format
- Groups related information for easier reading
- Pure Markdown output compatible with any Markdown viewer

## Requirements

- Python 3.6+
- gemmi library
