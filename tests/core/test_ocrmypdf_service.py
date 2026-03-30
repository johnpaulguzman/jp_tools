from jp_tools.core.ocrmypdf_service import OCRmyPDFService
from jp_tools.core.ports import OCRmyPDFPort


class DummyOCRmyPDFPort(OCRmyPDFPort):
    def ocr_pdf(self, input_file, extra_args=None, use_defaults=True):
        if extra_args:
            return f"ocr:{input_file}:{use_defaults}:{' '.join(extra_args)}"
        return f"ocr:{input_file}:{use_defaults}"


def test_ocr_pdf():
    service = OCRmyPDFService(DummyOCRmyPDFPort())
    assert service.ocr_pdf("file.pdf") == "ocr:file.pdf:True"
    assert (
        service.ocr_pdf("file.pdf", extra_args=["--deskew", "--language", "eng"])
        == "ocr:file.pdf:True:--deskew --language eng"
    )
    assert (
        service.ocr_pdf("file.pdf", extra_args=["--redo-ocr"], use_defaults=False)
        == "ocr:file.pdf:False:--redo-ocr"
    )
