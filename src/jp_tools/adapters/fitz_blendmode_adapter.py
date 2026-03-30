from jp_tools.core.ports import BlendModePort
from jp_tools.infra.logging_config import get_logger

import fitz

import os
import shutil
from typing import Optional

logger = get_logger(__name__)


class FitzBlendModeAdapter(BlendModePort):
    def overwrite_blendmode(self, input_file: str, blend_mode: str = "Darken") -> None:
        input_file = os.path.normpath(input_file)
        output_file = input_file + "-output"
        try:
            with fitz.open(input_file) as doc:
                for page in doc.pages():
                    annots = page.annots() or []
                    for annot in annots:
                        annot.update(blend_mode=blend_mode)
                doc.ez_save(output_file)
            shutil.move(output_file, input_file)
            logger.info(f"Overwritten blend_mode={blend_mode} to file {input_file}")
        except FileNotFoundError as e:
            logger.error(f"Failed to open PDF file {input_file}: {e}")
            if os.path.exists(output_file):
                os.unlink(output_file)
            raise
        except Exception as e:
            logger.error(f"Failed to update blend mode for {input_file}: {e}")
            if os.path.exists(output_file):
                os.unlink(output_file)
            raise
