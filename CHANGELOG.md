# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

### Changed

### Deprecated

### Removed

### Fixed

### Security

## [0.1.0] - 2024-03-30

### Added

- Initial release with OCRmyPDF, Nougat OCR, and PyMuOCR support
- PDF annotation blend mode management
- File search with regex patterns
- Docker-integrated OCR pipeline
- Real-time log streaming from Docker containers
- Comprehensive test suite (71 tests, 92% coverage)
- CLI interface with multiple subcommands

### Features

- `jpt obm` - Overwrite PDF annotation blend modes
- `jpt search` - Search files by regex pattern
- `jpt ocrmypdf` - Run OCRmyPDF via Docker with sensible defaults
- `jpt nougatocr` - Nougat OCR for markdown extraction
- `jpt pymuocr` - PyMuOCR for lightweight OCR without Docker
- File watching capability for automated blend mode updates
- Streaming search results for large file sets

[Unreleased]: https://github.com/johnpaulguzman/jp_tools/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/johnpaulguzman/jp_tools/releases/tag/v0.1.0
