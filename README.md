# jp_tools

> Comprehensive PDF and file search utilities with Docker-based OCR capabilities.

JP Tools provides a command-line suite of utilities for PDF manipulation, text extraction, and searching. It supports multiple OCR backends (OCRmyPDF, Nougat, PyMuOCR) and includes features for modifying PDF annotations and performing intelligent file searches.

![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-71%20passing-brightgreen)](tests/)
[![Coverage](https://img.shields.io/badge/Coverage-92%25-brightgreen)](#testing)

## Features

- 📄 **PDF Annotation Management** - Overwrite or modify blend modes in PDF annotations with optional file watching
- 🔍 **Intelligent File Search** - Search files by pattern with full regex support, including annotation-based searching
- 🧠 **Multiple OCR Backends**
  - OCRmyPDF with Docker (optimized for accuracy)
  - Nougat OCR (extracts to markdown)
  - PyMuOCR (no Docker required)
- ⚡ **Real-time Progress** - Stream OCR operations as they happen
- 🐳 **Docker Integration** - Automatic container management and cleanup

## Requirements

- **Python 3.8+**
- **Docker** (for OCRmyPDF and Nougat commands)
  - Tesseract OCR engine (pulled automatically by OCRmyPDF)
  - Nougat image for markdown extraction

## Installation

### Quick Install

```bash
pip install git+https://github.com/johnpaulguzman/jp_tools.git
```

### From Source

```bash
git clone https://github.com/johnpaulguzman/jp_tools.git
cd jp_tools
pip install .
```

### Development Setup (with testing)

```bash
pip install -e ".[dev]"
pytest  # Verify installation (should see 71 tests pass)
```

## Quick Start

Show all available commands:

```bash
jpt --help
```

### Common Usage Examples

#### Overwrite PDF Annotation Blend Modes

Make annotations use "Darken" blend mode for better visibility:

```bash
jpt obm document.pdf Darken
```

Watch a file and auto-update on save:

```bash
jpt obm document.pdf Normal --watch
```

Supported modes: Normal, Lighten, Darken, ColorDodge, ColorBurn, Overlay, SoftLight, HardLight, Multiply, Screen, Add, etc.

#### Search Files with Regex

Search all PDFs for "TODO":

```bash
jpt search ".*\.pdf$" "TODO:"
```

Search nested directories with annotations:

```bash
jpt search "^./notes/.*\.txt$" "completed" --annotation
```

The search command streams results as they're found, supporting full regex patterns.

#### OCR with OCRmyPDF (Docker)

Create an OCR'd PDF with default accuracy settings:

```bash
jpt ocrmypdf scanned_document.pdf
# Output: scanned_document-ocr.pdf
```

jp_tools defaults emphasize accuracy:

- ✓ Force OCR even if text exists
- ✓ Auto-rotate and deskew pages
- ✓ Clean up artifacts
- ✓ 10-minute tesseract timeout

Pass additional flags while keeping defaults:

```bash
jpt ocrmypdf file.pdf --tesseract-timeout 300 --optimize 3
```

Use only custom flags:

```bash
jpt ocrmypdf file.pdf --no-defaults --language deu+eng
```

#### Nougat OCR (Markdown Extraction)

Start the Nougat service:

```bash
jpt nougatocr up
```

Convert PDF to structured markdown:

```bash
jpt nougatocr md research_paper.pdf
# Output: research_paper.md
```

Convert page range:

```bash
jpt nougatocr md paper.pdf --pages 1-10
```

Stop service to free GPU memory:

```bash
jpt nougatocr down
```

#### PyMuOCR (Lightweight, No Docker)

Initialize backend:

```bash
jpt pymuocr up
```

Convert to markdown:

```bash
jpt pymuocr md document.pdf
```

## Architecture

jp_tools follows a **ports and adapters** pattern:

```
┌─────────────────────────────────────┐
│         CLI Layer                   │
│    (Command routing & parsing)      │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│       Adapter Layer                 │
│  (Nougat, OCRmyPDF, PyMuOCR)        │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│         Core Layer                  │
│  (Port interfaces & services)       │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│      Infrastructure Layer           │
│  (Docker, logging, filesystems)     │
└─────────────────────────────────────┘
```

- **Ports**: Abstract interfaces (e.g., `PDFOCRPort`, `SearchPort`)
- **Adapters**: Concrete implementations (Docker-based, file-based, etc.)
- **Services**: Business logic implementations
- **Docker Client**: Centralized subprocess and container management

## CLI Reference

```
jpt --help                          Show all commands
jpt obm <file> [mode] [--watch]     Overwrite annotation blendmode
jpt search <file-regex> <pattern>   Search files by pattern
jpt ocrmypdf <file> [--no-defaults] Run OCRmyPDF via Docker
jpt nougatocr {up,down,md}          Nougat OCR operations
jpt pymuocr {up,down,md}            PyMuOCR operations
```

## Testing

Run all tests with coverage report:

```bash
pytest
```

View coverage details:

```bash
pytest --cov=jp_tools --cov-report=html
# Open htmlcov/index.html in browser
```

jp_tools enforces 90% code coverage minimum.

## Development

The project uses:

- **pytest** for testing
- **pytest-cov** for coverage
- **black** for formatting (line length 100)

Format your code:

```bash
pip install -e ".[dev]"
black src/jp_tools tests
```

Run pre-commit checks:

```bash
pytest && black --check src/jp_tools tests
```

## Troubleshooting

### Docker Commands Fail

Verify Docker is running:

```bash
docker --version
docker ps
```

### OCRmyPDF Timeout

Increase tesseract timeout for complex documents:

```bash
jpt ocrmypdf document.pdf --tesseract-timeout 900
```

### Nougat GPU Not Working

Ensure nvidia-docker is configured:

```bash
docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi
```

## Contributing

Contributions welcome! Please:

1. ✅ Run tests: `pytest`
2. ✅ Maintain coverage ≥ 90%
3. ✅ Format with black
4. ✅ Add tests for new features

## License

MIT License - See [LICENSE](LICENSE) file

## Related Projects

- [OCRmyPDF](https://ocrmypdf.readthedocs.io/) - PDF OCR engine
- [Nougat](https://github.com/facebookresearch/nougat) - Academic PDF to markdown
- [PyMuPDF](https://pymupdf.readthedocs.io/) - PDF toolkit
