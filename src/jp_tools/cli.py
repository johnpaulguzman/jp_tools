"""Command-line interface for jp_tools utilities."""

import argparse
import logging
import sys

from jp_tools import jp_tools
from jp_tools.infra.logging_config import get_logger, set_log_level

logger = get_logger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="jp_tools: PDF annotation and file-search utilities"
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true", help="Enable verbose (debug) logging"
    )
    parser.add_argument("--version", action="version", version="%(prog)s 0.1.0")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # jpt obm: overwrite blendmode
    obm_parser = subparsers.add_parser("obm", help="Overwrite PDF annotation blend mode")
    obm_parser.add_argument("input_file", help="Path to PDF file")
    obm_parser.add_argument(
        "blend_mode", default="Darken", nargs="?", help="Blend mode (default: Darken)"
    )
    obm_parser.add_argument(
        "--watch",
        action="store_true",
        help="Watch file and auto-overwrite blend mode on save",
    )

    # jpt search: display_matches
    search_parser = subparsers.add_parser("search", help="Search files for a regex pattern")
    search_parser.add_argument("file_pattern", help="Regex to select files")
    search_parser.add_argument("pattern", help="Regex to search inside files")

    ocrmypdf_parser = subparsers.add_parser(
        "ocrmypdf",
        help="Run OCRmyPDF in Docker to create a PDF with -ocr suffix",
    )
    ocrmypdf_parser.add_argument(
        "--no-defaults",
        action="store_true",
        help="Disable jp_tools accuracy-first OCRmyPDF defaults and pass only your flags",
    )
    ocrmypdf_parser.add_argument("input_file", help="Path to PDF file")

    # jpt nougatocr up/down/md
    nougatocr_parser = subparsers.add_parser(
        "nougatocr", help="Nougat OCR operations (container-based)"
    )
    nougatocr_subparsers = nougatocr_parser.add_subparsers(dest="nougatocr_cmd", required=True)

    nougatocr_subparsers.add_parser("up", help="Start Nougat OCR backend")
    nougatocr_subparsers.add_parser("down", help="Stop Nougat OCR backend")
    nougatocr_md_parser = nougatocr_subparsers.add_parser(
        "md", help="Convert PDF to markdown using Nougat OCR"
    )
    nougatocr_md_parser.add_argument("input_file", help="Path to PDF file")
    nougatocr_md_parser.add_argument(
        "--pages", type=str, default=None, help="Page range in format start-stop"
    )

    # jpt pymuocr up/down/md
    pymuocr_parser = subparsers.add_parser("pymuocr", help="PyMuPDF OCR operations (no container)")
    pymuocr_subparsers = pymuocr_parser.add_subparsers(dest="pymuocr_cmd", required=True)

    pymuocr_subparsers.add_parser("up", help="Initialize PyMuOCR backend")
    pymuocr_subparsers.add_parser("down", help="Shutdown PyMuOCR backend")
    pymuocr_md_parser = pymuocr_subparsers.add_parser(
        "md", help="Convert PDF to markdown using PyMuPDF OCR"
    )
    pymuocr_md_parser.add_argument("input_file", help="Path to PDF file")
    pymuocr_md_parser.add_argument(
        "--pages", type=str, default=None, help="Page range in format start-stop"
    )

    # jpt check-gpu
    subparsers.add_parser("check-gpu", help="Check Docker and NVIDIA GPU availability")

    args, extra_args = parser.parse_known_args()

    if args.verbose:
        set_log_level(logging.DEBUG)

    if args.command != "ocrmypdf" and extra_args:
        parser.error(f"unrecognized arguments: {' '.join(extra_args)}")

    if args.command == "obm":
        if getattr(args, "watch", False):
            jp_tools.watch_and_overwrite_blendmode(args.input_file, args.blend_mode)
        else:
            jp_tools.overwrite_blendmode(args.input_file, args.blend_mode)
    elif args.command == "search":
        jp_tools.display_matches(args.file_pattern, args.pattern)
    elif args.command == "ocrmypdf":
        jp_tools.run_ocrmypdf(
            args.input_file,
            extra_args,
            use_defaults=not args.no_defaults,
        )
    elif args.command == "nougatocr":
        if args.nougatocr_cmd == "up":
            jp_tools.ocr_up()
        elif args.nougatocr_cmd == "down":
            jp_tools.ocr_down()
        elif args.nougatocr_cmd == "md":
            jp_tools.to_markdown(args.input_file, pages=args.pages)
        else:
            nougatocr_parser.print_help()
            sys.exit(1)
    elif args.command == "pymuocr":
        if args.pymuocr_cmd == "up":
            jp_tools.pymuocr_up()
        elif args.pymuocr_cmd == "down":
            jp_tools.pymuocr_down()
        elif args.pymuocr_cmd == "md":
            jp_tools.pymuocr_to_markdown(args.input_file, pages=args.pages)
        else:
            pymuocr_parser.print_help()
            sys.exit(1)
    elif args.command == "check-gpu":
        ok = jp_tools.run_gpu_check()
        if not ok:
            sys.exit(1)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
