from jp_tools.core.ports import BlendModePort
from jp_tools.infra.logging_config import get_logger

import fitz

import os
import pathlib
import shutil
import tempfile
from typing import Optional

logger = get_logger(__name__)


class FitzBlendModeAdapter(BlendModePort):
    def overwrite_blendmode(self, input_file: str, blend_mode: str = "Darken") -> None:
        input_path = pathlib.Path(input_file).expanduser()
        temp_path: Optional[pathlib.Path] = None
        try:
            fd, temp_name = tempfile.mkstemp(
                dir=str(input_path.parent),
                prefix=f"{input_path.stem}-",
                suffix=".pdf",
            )
            os.close(fd)
            temp_path = pathlib.Path(temp_name)
            with fitz.open(str(input_path)) as doc:
                for page in doc.pages():
                    annots = page.annots() or []
                    for annot in annots:
                        annot.update(blend_mode=blend_mode)
                doc.ez_save(str(temp_path))
            shutil.move(str(temp_path), str(input_path))
            temp_path = None  # consumed by move
            logger.info(f"Overwritten blend_mode={blend_mode} to file {input_path}")
        except FileNotFoundError as e:
            logger.error(f"Failed to open PDF file {input_path}: {e}")
            raise
        except Exception as e:
            logger.error(f"Failed to update blend mode for {input_path}: {e}")
            raise
        finally:
            if temp_path is not None and temp_path.exists():
                temp_path.unlink()
