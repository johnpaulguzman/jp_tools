# jp_tools

> PDF and file search utilities with Docker-based OCR capabilities.

JP Tools provides a command-line suite of utilities for PDF manipulation, text extraction, and searching. It supports multiple OCR backends (OCRmyPDF, Nougat, PyMuOCR) and includes features for modifying PDF annotations and performing file searches.

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## Features

- **PDF Annotation Management** — Overwrite blend modes in PDF annotations with optional file watching
- **File Search** — Regex search across PDF text, annotations, and text files
- **Multiple OCR Backends**
  - OCRmyPDF via Docker (accuracy-first defaults)
  - Nougat OCR (GPU-accelerated markdown extraction)
  - PyMuOCR (no Docker required)
- **Docker Integration** — Automatic container management and cleanup
- **GPU Diagnostics** — Built-in check to verify Docker + NVIDIA GPU are working

## Requirements

- Python 3.10+
- Docker (for `ocrmypdf` and `nougatocr` commands)

## Installation

```bash
pip install git+https://github.com/johnpaulguzman/jp_tools.git
```

**From source:**

```bash
git clone https://github.com/johnpaulguzman/jp_tools.git
cd jp_tools
pip install .
```

**Development:**

```bash
pip install -e ".[dev]"
pytest
```

## Usage

```
jpt --help
jpt --version
```

### Overwrite PDF Annotation Blend Modes

```bash
jpt obm document.pdf Darken
jpt obm document.pdf Normal --watch   # auto-reapply on each save
```

Supported modes: Normal, Lighten, Darken, ColorDodge, ColorBurn, Overlay, SoftLight, HardLight, Multiply, Screen, Add, etc.

### Search Files with Regex

```bash
jpt search "." "[Rr]eali[sz]ed niche"
jpt search ".*\.pdf$" "TODO:"
jpt search "^./notes/.*\.txt$" "completed"
```

Results stream in real-time and include page/line numbers and highlighted matches. Searches both page text (`P.n`) and annotations (`A.n`) in PDFs, and individual lines (`L.n`) in text files.

### OCRmyPDF (Docker)

```bash
jpt ocrmypdf scanned_document.pdf
# Output: scanned_document-ocr.pdf
```

Default settings emphasize accuracy: force-OCR, auto-rotate, deskew, clean, 10-minute tesseract timeout.

```bash
jpt ocrmypdf file.pdf --tesseract-timeout 300     # pass extra flags
jpt ocrmypdf file.pdf --no-defaults --language deu # bypass defaults entirely
```

### Nougat OCR (Markdown Extraction)

```bash
jpt nougatocr up                              # start GPU container
jpt nougatocr md research_paper.pdf           # → research_paper.md
jpt nougatocr md paper.pdf --pages 1-10       # page range
jpt nougatocr down                            # free GPU memory
```

### PyMuOCR (No Docker)

```bash
jpt pymuocr up
jpt pymuocr md document.pdf                   # → document.md
jpt pymuocr down
```

### Verify Docker GPU Setup

```bash
jpt check-gpu
```

Runs three checks and prints pass/fail output:

1. Docker CLI is on PATH
2. Docker daemon is running
3. `nvidia-smi` runs inside the Nougat container with `--gpus all`

Reuses `falcomaster3000/nougat:latest` — no extra image pull needed. Exits with code 1 if any check fails, making it usable in scripts.

Example output (all passing):

```
Docker + NVIDIA GPU Check
=============================================
  ✓  Docker CLI available
     Docker version 24.0.5
  ✓  Docker daemon running
     Server Version: 24.0.5

  Running: docker run --rm --gpus all falcomaster3000/nougat:latest nvidia-smi
  (pulls the image on first run if not already cached)

  ✓  GPU accessible inside container
     +-----------------------------------------------------------------------------+
     | NVIDIA-SMI 535.86.10    Driver Version: 535.86.10    CUDA Version: 12.2     |
     ...

=============================================
  ✓  All checks passed — Docker GPU is working.
```

## CLI Reference

```
jpt [--verbose] [--version] <command>

Commands:
  obm <file> [mode] [--watch]     Overwrite annotation blend mode
  search <file-regex> <pattern>   Search files by regex
  ocrmypdf <file> [--no-defaults] Run OCRmyPDF via Docker
  nougatocr {up,down,md}          Nougat OCR operations
  pymuocr {up,down,md}            PyMuOCR operations
  check-gpu                       Verify Docker + NVIDIA GPU

Options:
  -v, --verbose                   Enable debug logging
  --version                       Show version and exit
```

## Architecture

jp_tools uses a **ports and adapters** pattern separating business logic from infrastructure:

- **Ports** (`core/ports.py`) — Abstract interfaces (`PDFOCRPort`, `PDFScannerPort`, etc.)
- **Adapters** (`adapters/`) — Concrete implementations (Docker-based, file-based)
- **Services** (`core/`) — Thin orchestration layer
- **Infrastructure** (`infra/`) — Docker subprocess management and logging

## Testing

```bash
pytest                                     # run all tests (90% coverage enforced)
pytest --cov=jp_tools --cov-report=html    # generate HTML coverage report
```

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, standards, and PR process.

## Troubleshooting

**Docker commands fail** — Verify Docker is running: `docker ps`

**OCRmyPDF timeout** — Increase timeout: `jpt ocrmypdf document.pdf --tesseract-timeout 900`

**Nougat GPU not working** — Run `jpt check-gpu` for a step-by-step diagnostic.

## License

MIT — see [LICENSE](LICENSE)

## Related Projects

- [OCRmyPDF](https://ocrmypdf.readthedocs.io/)
- [Nougat](https://github.com/facebookresearch/nougat)
- [PyMuPDF](https://pymupdf.readthedocs.io/)