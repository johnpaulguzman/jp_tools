# Contributing to jp_tools

**Thank you for your interest in contributing to jp_tools!** This document provides guidelines and instructions for contributors.

## Quick Links

- [Getting Started](#getting-started)
- [Code Standards](#code-standards)
- [Testing](#testing)
- [Submitting Changes](#submitting-changes)
- [Reporting Issues](#reporting-issues)
- [Building & Releasing](#building--releasing)

## Getting Started

### Prerequisites

- Python 3.8 or higher
- Docker (for testing OCR features)
- Git

### Development Setup

1. **Fork and Clone**

   ```bash
   git clone https://github.com/johnpaulguzman/jp_tools.git
   cd jp_tools
   ```

2. **Create a Virtual Environment**

   ```bash
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   ```

3. **Install in Development Mode**

   ```bash
   pip install -e ".[dev]"
   ```

4. **Verify Installation**
   ```bash
   jpt --help
   pytest
   ```

## Code Standards

### Python Style

We use **black** with 100-character line length:

```bash
# Format code
black src/jp_tools tests

# Check formatting without changes
black --check src/jp_tools tests
```

### Type Hints

Type hints are encouraged for public APIs:

```python
from pathlib import Path
from typing import Optional

def process_pdf(input_file: Path, output_file: Optional[Path] = None) -> Path:
    """Process a PDF file.

    Args:
        input_file: Path to input PDF
        output_file: Optional custom output path

    Returns:
        Path to processed PDF
    """
```

### Imports

Organize imports in this order:

```python
# Standard library
import logging
from pathlib import Path

# Third-party
import requests
from termcolor import colored

# Local
from jp_tools.core.ports import OCRPort
from jp_tools.infra.docker_client import DockerClient
```

## Testing

### Running Tests

```bash
# All tests with coverage
pytest

# Specific test file
pytest tests/adapters/test_docker_client.py -v

# Single test
pytest tests/adapters/test_docker_client.py::test_start_creates_new_container -v

# With coverage report
pytest --cov=jp_tools --cov-report=html
# Open htmlcov/index.html
```

### Writing Tests

- **Location**: `tests/` directory
- **Naming**: `test_*.py` for files, `test_*()` for functions
- **Coverage**: 90% minimum required
- **Mocking**: Use `pytest-mock` for external dependencies

Example:

```python
def test_docker_client_raises_on_failure(mocker):
    """Verify DockerClient raises RuntimeError on Docker failure."""
    mock_popen = mocker.patch("subprocess.Popen")
    mock_process = mocker.MagicMock()
    mock_process.wait.return_value = 1  # Non-zero exit code
    mock_popen.return_value = mock_process

    client = DockerClient("test_image")
    with pytest.raises(RuntimeError):
        client.run()
```

### Coverage Requirements

- **Minimum**: 90% for all code
- **Check**: `pytest` (automatic check)
- **Report**: View with `pytest --cov=jp_tools --cov-report=html`

## Submitting Changes

### Branch Naming

Use descriptive branch names:

```
feat/add-nougat-gpu-support
fix/docker-timeout-handling
docs/update-readme-examples
refactor/simplify-ocr-service
test/improve-coverage
```

### Commit Messages

Use conventional commits format:

```
feat: add support for custom OCRmyPDF arguments

feat(docker): improve error handling for timeout scenarios
When Docker processes timeout, provide clearer error messages
and retry mechanisms.

Fixes #123
```

Format:

- **Type**: feat, fix, docs, refactor, test, chore, ci, perf
- **Scope** (optional): area affected
- **Description**: Present tense, lowercase, no period
- **Body** (optional): Explain what and why
- **Footer** (optional): Issue references

### Pull Request Process

1. **Create Feature Branch**

   ```bash
   git checkout -b feat/my-feature
   ```

2. **Make Changes**
   - Implement your feature or fix
   - Add/update tests
   - Update documentation if needed

3. **Test Locally**

   ```bash
   pytest                        # All tests pass
   black --check src tests       # Code formatted
   pytest --cov=jp_tools        # Coverage good
   ```

4. **Push to Fork**

   ```bash
   git push origin feat/my-feature
   ```

5. **Create Pull Request**
   - Use PR template from `.github/PULL_REQUEST_TEMPLATE.md`
   - Link related issues
   - Describe what and why
   - Reference test coverage

6. **Address Review Comments**
   - Make requested changes
   - Push additional commits
   - Re-request review

### Code Review Checklist

**For contributors:**

- [ ] Tests pass locally
- [ ] Coverage maintained (90%+)
- [ ] Code formatted with black
- [ ] Commit messages clear
- [ ] Documentation updated
- [ ] No breaking changes (or documented)

**For reviewers:**

- [ ] Follows code standards
- [ ] Tests are comprehensive
- [ ] No obvious bugs
- [ ] Consistent with project style
- [ ] Documentation clear

## Reporting Issues

### Bug Reports

Use `.github/ISSUE_TEMPLATE/bug_report.md` for structure.

Include:

- Python version
- OS and version
- jp_tools version
- Exact command and output
- Full error traceback
- Steps to reproduce

### Feature Requests

Use `.github/ISSUE_TEMPLATE/feature_request.md` for structure.

Consider:

- User benefit
- Use cases
- Integration with existing features
- Implementation complexity

### Security Issues

**Do not** open public issues for security vulnerabilities.

See [SECURITY.md](SECURITY.md) for reporting process.

## Project Structure

Understanding the codebase:

```
jp_tools/
├── src/jp_tools/
│   ├── cli.py              # Command-line interface
│   ├── jp_tools.py         # Main entry point
│   ├── adapters/           # Implementation classes
│   │   ├── ocrmypdf_*      # OCRmyPDF Docker adapter
│   │   ├── nougat_*        # Nougat OCR adapter
│   │   └── pymuocr_*       # PyMuOCR adapter
│   ├── core/               # Business logic
│   │   ├── ports.py        # Abstract interfaces
│   │   ├── ocrmypdf_service.py
│   │   └── pdfocr_service.py
│   └── infra/              # Low-level utilities
│       ├── docker_client.py
│       └── logging_config.py
├── tests/
│   ├── adapters/
│   ├── core/
│   └── infra/
├── CONTRIBUTING.md         # This file
├── README.md
├── LICENSE
└── pyproject.toml
```

### Key Classes

- **DockerClient** (`infra/docker_client.py`) - Centralized Docker subprocess management
- **PDFOCRPort** (`core/ports.py`) - Abstract OCR interface
- **NougatPDFOCRAdapter** - Nougat implementation
- **OCRmyPDFAdapter** - OCRmyPDF implementation
- **PyMuOCRAdapter** - PyMuOCR implementation

## Building & Releasing

### Local Testing

```bash
# Install in development mode
pip install -e .

# Test command
jpt --help

# Run full test suite
pytest
```

### Releasing

Maintainers only:

```bash
# Update version in pyproject.toml
# Update CHANGELOG.md
# Create git tag

git tag v0.2.0
git push --tags
```

GitHub Actions will automatically:

1. Run tests
2. Build distribution packages
3. Upload to PyPI

## Questions?

- Check existing issues
- Open a discussion issue
- Email guzmanjps@gmail.com

## Code of Conduct

Please be respectful and inclusive in all interactions.

## License

By contributing, you agree your code will be licensed under MIT License.

---

**Happy coding!** 🙏
