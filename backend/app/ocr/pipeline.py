from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import perf_counter

import cv2
import fitz
import numpy as np

from .engines import OCRResult, OCREngine
from .preprocessing import PreprocessConfig, preprocess_image


@dataclass
class DocumentOCRResult:
    text: str
    elapsed_ms: int
    source_type: str
    engine: str
    pages: int = 1
    error: str | None = None


def _digital_pdf_text(path: str | Path) -> tuple[str, int]:
    document = fitz.open(str(path))
    try:
        text = '\n'.join(page.get_text('text') for page in document).strip()
        return text, len(document)
    finally:
        document.close()


def _render_pdf(path: str | Path) -> list[np.ndarray]:
    document = fitz.open(str(path))
    try:
        pages = []
        for page in document:
            pixmap = page.get_pixmap(matrix=fitz.Matrix(2.0, 2.0), alpha=False)
            image = np.frombuffer(pixmap.samples, dtype=np.uint8).reshape(pixmap.height, pixmap.width, pixmap.n)
            if pixmap.n == 4:
                image = cv2.cvtColor(image, cv2.COLOR_RGBA2BGR)
            else:
                image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
            pages.append(image)
        return pages
    finally:
        document.close()


def recognize_document(path: str | Path, engine: OCREngine, preprocess: bool = True, preprocess_config: PreprocessConfig | None = None) -> DocumentOCRResult:
    path = Path(path)
    started = perf_counter()
    suffix = path.suffix.lower()
    if suffix == '.pdf':
        digital_text, pages = _digital_pdf_text(path)
        if digital_text:
            return DocumentOCRResult(digital_text, round((perf_counter() - started) * 1000), 'digital_pdf', 'pymupdf', pages=pages)
        images = _render_pdf(path)
        source_type = 'scanned_pdf'
    else:
        image = cv2.imread(str(path))
        if image is None:
            raise ValueError(f'Gagal membaca file gambar: {path}')
        images = [image]
        source_type = 'image'

    outputs: list[str] = []
    errors: list[str] = []
    for image in images:
        prepared = preprocess_image(image, preprocess_config) if preprocess else image
        result: OCRResult = engine.recognize(prepared)
        if result.text:
            outputs.append(result.text)
        if result.error:
            errors.append(result.error)
    return DocumentOCRResult('\n\n'.join(outputs).strip(), round((perf_counter() - started) * 1000), source_type, engine.name, pages=len(images), error='; '.join(errors) or None)
