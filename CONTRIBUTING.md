# Contributing to jp_tools

Thank you for your interest in contributing! We welcome bug reports, feature requests, and pull requests.

## Getting Started

### Development Installation

```bash
git clone https://github.com/johnpaulguzman/jp_tools.git
cd jp_tools
pip install -e ".[dev]"
```

### Run Tests

All tests must pass before submitting a PR:

```bash
pytest
```

This runs 71 tests and enforces 90% code coverage.

## Code Standards

### Style Guide

- **Formatter**: [black](https://github.com/psf/black) with line length 100
- **Linter**: [pylint](https://www.pylint.org/) (optional but recommended)
- **Type Hints**: Strongly encouraged for public APIs

Format your code before committing:

```bash
black src/jp_tools tests
```

### Testing Requirements

- Add tests for all new features
- Maintain minimum 90% code coverage
- Run tests locally: `pytest`
- Check coverage: `pytest --cov=jp_tools --cov-report=html`

### Commit Messages

Use clear, descriptive commit messages:

```
feat: add support for custom OCRmyPDF arguments
fix: handle Docker TimeoutError gracefully
docs: update README with Nougat examples
refactor: extract log-streaming helper
test: add edge case for stdin EOF
```

## Submission Process

1. **Fork** the repository
2. **Create a feature branch**: `git checkout -b feat/my-feature`
3. **Make changes** and test locally: `pytest`
4. **Commit** with clear messages
5. **Push** to your fork
6. **Create a Pull Request** with:
   - Clear description of changes
   - Reference to any related issues
   - Evidence that tests pass (copy-paste of `pytest -q` output)

## Bug Reports

When reporting bugs, include:

- Python version: `python --version`
- Your command and output
- Full error traceback
- System OS (Windows/macOS/Linux)
- Whether Docker is running (for OCR commands)

## Feature Requests

For feature requests, consider:

- Will this benefit many users?
- Is there a workaround?
- How would this integrate with existing features?
- Are there design implications?

## Project Structure

Understanding the codebase:

```
src/jp_tools/
├── cli.py                    # Command routing
├── jp_tools.py               # Main orchestration
├── adapters/                 # Docker/API implementations
│   ├── ocrmypdf_*           # OCRmyPDF adapter
│   ├── nougat_*             # Nougat OCR adapter
│   └── pymuocr_*            # PyMuOCR adapter
├── core/                     # Business logic
│   ├── ports.py             # Abstract interfaces
│   ├── ocrmypdf_service.py  # OCRmyPDF orchestration
│   └── pdfocr_service.py    # PDF OCR service
└── infra/                    # Low-level utilities
    └── docker_client.py     # Docker subprocess management
```

### Key Classes

- **DockerClient** - `infra/docker_client.py` - Centralized Docker subprocess management
- **PDFOCRPort** - `core/ports.py` - Abstract OCR interface
- **NougatPDFOCRAdapter** - `adapters/nougat_pdfocr_adapter.py` - Nougat implementation
- **OCRmyPDFAdapter** - `adapters/ocrmypdf_docker_adapter.py` - OCRmyPDF implementation

## Areas for Contribution

### High Priority

- [ ] Windows pathlib compatibility improvements
- [ ] macOS GPU acceleration for Nougat
- [ ] Progress indicators for long-running OCR
- [ ] Configuration file support (.jp_toolsrc)

### Medium Priority

- [ ] Additional blend modes documentation
- [ ] Performance benchmarks and optimization
- [ ] More comprehensive search filters
- [ ] Batch processing for multiple PDFs

### Low Priority

- [ ] Additional OCR backends (EasyOCR, etc.)
- [ ] Web API wrapper
- [ ] GUI application

## Questions?

Feel free to:

- Open an issue for discussion
- Check existing issues for similar questions
- Add labels: `question`, `discussion`, `help-wanted`

Thank you for contributing! 🙏
