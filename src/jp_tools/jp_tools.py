"""jp_tools: PDF annotation and file-search utilities.

Wires adapters and core services, exposing public methods for CLI usage.
"""

from jp_tools.adapters.fitz_blendmode_adapter import FitzBlendModeAdapter
from jp_tools.adapters.fitz_page_scanner_adapter import FitzPageScannerAdapter
from jp_tools.adapters.nougat_pdfocr_adapter import NougatPDFOCRAdapter
from jp_tools.adapters.ocrmypdf_docker_adapter import OCRmyPDFDockerAdapter
from jp_tools.adapters.pymuocr_pdfocr_adapter import PyMuOCRPDFOCRAdapter
from jp_tools.adapters.text_file_scanner import TextFileScanner
from jp_tools.adapters.watchdog_filewatcher_adapter import WatchdogFileWatcherAdapter
from jp_tools.core.blendmode_service import BlendModeService
from jp_tools.core.ocrmypdf_service import OCRmyPDFService
from jp_tools.core.pdfocr_service import PDFOCRService
from jp_tools.core.search_service import SearchService
from jp_tools.infra.gpu_check import run_gpu_check

# Instantiate adapters
_blendmode_adapter = FitzBlendModeAdapter()
_ocrmypdf_adapter = OCRmyPDFDockerAdapter()
_pdfocr_adapter = NougatPDFOCRAdapter()
_pymuocr_adapter = PyMuOCRPDFOCRAdapter()
_page_scanner_adapter = FitzPageScannerAdapter()
_text_scanner = TextFileScanner()
_filewatcher_adapter = WatchdogFileWatcherAdapter()

# Wire core services
blendmode_service = BlendModeService(_blendmode_adapter, _filewatcher_adapter)
ocrmypdf_service = OCRmyPDFService(_ocrmypdf_adapter)
pdfocr_service = PDFOCRService(_pdfocr_adapter)
pymuocr_service = PDFOCRService(_pymuocr_adapter)
search_service = SearchService(_page_scanner_adapter, _text_scanner)

# Expose public methods for CLI
overwrite_blendmode = blendmode_service.overwrite_blendmode
watch_and_overwrite_blendmode = blendmode_service.watch_and_overwrite_blendmode
run_ocrmypdf = ocrmypdf_service.ocr_pdf
ocr_up = pdfocr_service.ocr_up
ocr_down = pdfocr_service.ocr_down
to_markdown = pdfocr_service.to_markdown
pymuocr_up = pymuocr_service.ocr_up
pymuocr_down = pymuocr_service.ocr_down
pymuocr_to_markdown = pymuocr_service.to_markdown
display_matches = search_service.display_matches
