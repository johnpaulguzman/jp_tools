# Contributing to jp_tools

Contributions are welcome — bug reports, feature requests, and pull requests alike.

## Development Setup

```bash
git clone https://github.com/johnpaulguzman/jp_tools.git
cd jp_tools
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -e ".[dev]"
cp .git-hooks/pre-commit .git/hooks/pre-commit  # install black pre-commit hook
jpt --help                      # verify installation
pytest                          # run tests
```

## Code Standards

- **Formatter**: [black](https://github.com/psf/black) with 100-character line length
- **Type hints**: required on public APIs
- **Comments**: only when the *why* is non-obvious — not to describe what the code does

```bash
black src/jp_tools tests         # format
black --check src/jp_tools tests # check without changes
```

## Testing Requirements

- Minimum 90% code coverage (enforced by pytest)
- Add tests for all new features
- Use `monkeypatch` for dependency injection in tests; `pytest-mock` for call verification

```bash
pytest                               # all tests + coverage check
pytest tests/adapters/test_docker_client.py -v   # single file
pytest --cov=jp_tools --cov-report=html          # HTML coverage report
```

## Commit Messages

Use conventional commits:

```
feat: add support for custom OCRmyPDF arguments
fix: handle Docker timeout gracefully
docs: update README examples
refactor: extract log-streaming helper
test: add edge case for stdin EOF
```

## Pull Request Process

1. Create a feature branch: `git checkout -b feat/my-feature`
2. Implement changes and add/update tests
3. Run `pytest && black --check src tests` — both must pass
4. Push and open a PR with a clear description of what changed and why

**Checklist before submitting:**

- [ ] Tests pass locally
- [ ] Coverage ≥ 90%
- [ ] Code formatted with black
- [ ] No breaking changes (or clearly documented)

## Bug Reports

Include:
- Python version (`python --version`)
- OS
- Exact command and full error traceback
- Whether Docker is running (for OCR commands)

## Project Structure

```
src/jp_tools/
├── cli.py              # CLI argument parsing and routing
├── jp_tools.py         # Dependency wiring
├── adapters/           # Concrete port implementations
├── core/               # Business logic and port interfaces
└── infra/              # Docker client, logging
tests/
├── adapters/
├── core/
└── test_cli.py
```

## Areas for Contribution

**High priority:**
- macOS GPU acceleration for Nougat
- Configuration file support (`.jp_toolsrc`)
- Batch processing for multiple PDFs

**Medium priority:**
- More comprehensive search filters
- Performance benchmarks

**Low priority:**
- Additional OCR backends (EasyOCR, etc.)

## Releasing

```bash
# Update version in pyproject.toml and CHANGELOG.md, then:
git tag v0.2.0
git push --tags
```

## Questions?

Open an issue or email guzmanjps@gmail.com.