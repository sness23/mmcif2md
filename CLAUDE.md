# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Build/Run Commands
- Run script: `python mmcif2md.py input_file.cif [output_file.md]`
- Install dependencies: `pip install gemmi`

## Code Style Guidelines
- **Imports**: Use standard library imports first, then third-party libraries
- **Formatting**: Follow PEP 8 conventions with 4-space indentation
- **Docstrings**: Use triple-quoted docstrings for functions explaining purpose and args
- **Functions**: Use snake_case for function names and variables
- **Error Handling**: Use appropriate exception handling with specific exceptions
- **Comments**: Include comments for complex operations
- **Types**: Consider adding type hints for function parameters and returns
- **Constants**: Use UPPER_CASE for constants
- **Variable Names**: Use descriptive names that reflect purpose

## Repository Structure
- `mmcif2md.py`: Main script for converting mmCIF files to Markdown
- Input files should be in mmCIF format (like `1erm.cif`)
- Output is Markdown format