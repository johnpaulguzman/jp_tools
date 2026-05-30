# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `jpt check-gpu` command to verify Docker + NVIDIA GPU setup (reuses `falcomaster3000/nougat:latest`, exits non-zero on failure)
- `--verbose` / `-v` CLI flag to enable debug-level logging
- `--version` CLI flag
- `set_log_level()` in `logging_config` for programmatic log level control

### Changed

- Minimum Python version raised from 3.8 to 3.10 (code already used 3.10+ union syntax)
- Default log level changed from DEBUG to INFO; pass `--verbose` for debug output
- Logging now uses a single root `jp_tools` logger instead of per-module handlers
- `FitzBlendModeAdapter` uses `tempfile.mkstemp` for atomic writes instead of a fixed `<file>-output` string
- `OCRmyPDFDockerAdapter._run_ocr_in_docker` return type corrected to `None`

### Fixed

- `FitzPageScannerAdapter.iter_annotation` now uses `.get("content", "")` to avoid `KeyError` on annotations without a content field
- `NougatPDFOCRAdapter.to_markdown` now raises a clear `RuntimeError` on non-JSON responses instead of propagating a raw `JSONDecodeError`
- `FitzBlendModeAdapter` temp file is cleaned up in a `finally` block on any failure path

## [0.1.0] - 2024-03-30

### Added

- Initial release with OCRmyPDF, Nougat OCR, and PyMuOCR support
- PDF annotation blend mode management
- File search with regex patterns across PDF text, annotations, and text files
- Docker-integrated OCR pipeline with stdin/stdout piping
- Real-time log streaming from Docker containers
- File watching with debounce for automated blend mode updates
- CLI interface: `obm`, `search`, `ocrmypdf`, `nougatocr`, `pymuocr`

[Unreleased]: https://github.com/johnpaulguzman/jp_tools/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/johnpaulguzman/jp_tools/releases/tag/v0.1.0