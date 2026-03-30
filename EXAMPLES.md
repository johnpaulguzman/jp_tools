# JP Tools Examples

This directory contains examples and advanced usage patterns for jp_tools.

## Basic Examples

### Search for TODOs in all Markdown files

```bash
jpt search ".*\.md$" "TODO|FIXME|XXX"
```

Output:

```
file.md:42: TODO: implement feature X
file.md:103: FIXME: handle edge case
notes.md:15: XXX: verify this logic
```

### Fix annotation blend modes in a batch

```bash
# Find all PDFs and set Darken blend mode
for pdf in **/*.pdf; do
    jpt obm "$pdf" Darken
done
```

### OCR a scanned document with custom page rotation

```bash
jpt ocrmypdf scanned_form.pdf --force-ocr --rotate-pages --tesseract-timeout 300
```

### Extract markdown from academic paper

```bash
# Start Nougat service
jpt nougatocr up

# Convert paper to markdown
jpt nougatocr md research_paper.pdf --pages 1-5

# Stop service to free GPU
jpt nougatocr down
```

## Advanced Examples

### Combining Search and OCR

Extract and search text from scanned documents:

```bash
# 1. Create OCR'd version
jpt ocrmypdf old_scan.pdf

# 2. Search the OCR'd PDF
jpt search "old_scan-ocr\.pdf" "important_keyword"
```

### Batch PDF Processing

Process multiple PDFs with progress tracking:

```bash
#!/bin/bash
# process_batch.sh
PDFs=(scans/*.pdf)
total=${#PDFs[@]}
current=0

for pdf in "${PDFs[@]}"; do
    ((current++))
    echo "[$current/$total] Processing $pdf..."
    jpt ocrmypdf "$pdf"
done
```

### Watch and Auto-Update Annotations

Monitor a PDF for changes and update blend modes:

```bash
jpt obm document.pdf Lighten --watch
# Runs in foreground, updates whenever document.pdf is modified
```

### Multi-Language OCR

OCR documents in multiple languages:

```bash
# English + German
jpt ocrmypdf document.pdf --language eng+deu

# English + Chinese
jpt ocrmypdf document.pdf --language eng+chi_sim
```

## Docker Behind Proxy

If you need to run Docker behind a corporate proxy:

```bash
# Set proxy environment variables
export HTTP_PROXY=http://proxy.company.com:8080
export HTTPS_PROXY=http://proxy.company.com:8080

# jp_tools will pass these to Docker
jpt ocrmypdf document.pdf
```

## Performance Tuning

### For Large Batches

```bash
# Increase tesseract timeout for complex pages
jpt ocrmypdf large_document.pdf --tesseract-timeout 900

# Enable optimization for smaller output
jpt ocrmypdf large.pdf --optimize 2
```

### For GPU-Based OCR (Nougat)

```bash
# Verify GPU access
docker run --rm --gpus all nvidia/cuda:11.8.0-base-ubuntu22.04 nvidia-smi

# Start Nougat (will use GPU automatically)
jpt nougatocr up
jpt nougatocr md paper.pdf
```

## Integration Examples

### Git Hook for Annotation Check

Add to `.git/hooks/pre-commit`:

```bash
#!/bin/bash
# Check modified PDFs have Darken blend mode
for pdf in $(git diff --name-only | grep \.pdf$); do
    if ! jpt search "^$pdf$" ".*"; then
        echo "Warning: $pdf might need OCR"
    fi
done
```

### Python Integration

```python
from jp_tools import jp_tools
from pathlib import Path

# Process PDFs programmatically
pdf_dir = Path("./documents")
for pdf in pdf_dir.glob("*.pdf"):
    print(f"Processing {pdf}")
    jp_tools.overwrite_blendmode(str(pdf), "Darken")
```

### Continuous Monitoring

```bash
#!/bin/bash
# Monitor directory for new PDFs and OCR them
watch -n 60 'for f in new_scans/*.pdf; do jpt ocrmypdf "$f" && rm "$f"; done'
```

## Troubleshooting Examples

### Check Docker Setup

```bash
# Verify Docker is accessible
docker ps

# Test OCRmyPDF image
docker run --rm ocrmypdf/ocrmypdf --version
```

### Debug Tesseract Issues

```bash
# Increase logging for debugging
jpt ocrmypdf document.pdf --verbose 2>&1 | head -50
```

### Check Python Paths

```python
from jp_tools.infra import docker_client
import subprocess

# Verify Docker is in PATH
result = subprocess.run(["which", "docker"], capture_output=True)
print(f"Docker path: {result.stdout.decode().strip()}")
```

## See Also

- [jp_tools README](../README.md)
- [OCRmyPDF Configuration](https://ocrmypdf.readthedocs.io/en/latest/cookbook.html)
- [Nougat Documentation](https://github.com/facebookresearch/nougat)
