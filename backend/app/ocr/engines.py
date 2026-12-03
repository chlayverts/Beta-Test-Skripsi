from abc import ABC, abstractmethod
from dataclasses import dataclass
import os
from pathlib import Path
from typing import Any

import cv2
import numpy as np


@dataclass
class OCRResult:
    text: str
    engine: str
    error: str | None = None


class OCREngine(ABC):
    name: str

    @abstractmethod
    def recognize(self, image: np.ndarray | str | Path) -> OCRResult:
        raise NotImplementedError


def _as_path_or_array(image: np.ndarray | str | Path) -> tuple[np.ndarray | None, str | None]:
    if isinstance(image, (str, Path)):
        path = str(image)
        array = cv2.imread(path)
        if array is None:
            raise ValueError(f'Gagal membaca gambar: {path}')
        return array, path
    return image, None


class TesseractEngine(OCREngine):
    name = 'tesseract'

    def __init__(self, lang: str = 'ind+eng', psm: int = 6):
        self.lang = lang
        self.psm = psm
        try:
            import pytesseract
            self._pytesseract = pytesseract
            available = set(pytesseract.get_languages(config=''))
            missing = [x for x in lang.split('+') if x not in available]
            if missing:
                raise RuntimeError(f'Bahasa Tesseract tidak tersedia: {missing}; tersedia={sorted(available)}')
        except ImportError as exc:
            raise RuntimeError('pytesseract belum terpasang') from exc

    def recognize(self, image: np.ndarray | str | Path) -> OCRResult:
        try:
            array, path = _as_path_or_array(image)
            config = f'--oem 3 --psm {self.psm}'
            text = self._pytesseract.image_to_string(path or array, lang=self.lang, config=config)
            return OCRResult(text=text.strip(), engine=self.name)
        except Exception as exc:
            return OCRResult(text='', engine=self.name, error=f'{type(exc).__name__}: {exc}')


class PaddleOCREngine(OCREngine):
    name = 'paddleocr'

    def __init__(self, lang: str = 'en'):
        try:
            from paddleocr import PaddleOCR
            enable_mkldnn = os.getenv('PADDLEOCR_ENABLE_MKLDNN', 'false').lower() in {'1', 'true', 'yes', 'on'}
            self._ocr = PaddleOCR(
                lang=lang,
                use_doc_orientation_classify=False,
                use_doc_unwarping=False,
                use_textline_orientation=False,
                enable_mkldnn=enable_mkldnn,
            )
        except ImportError as exc:
            raise RuntimeError('paddleocr/paddlepaddle belum terpasang') from exc
        except Exception as exc:
            raise RuntimeError(f'Gagal menginisialisasi PaddleOCR: {exc}') from exc

    @staticmethod
    def _result_text(result: Any) -> str:
        # PaddleOCR 3.x returns Result objects/dicts; keep compatibility with 2.x-like output.
        if hasattr(result, 'json'):
            result = result.json
        if callable(result):
            result = result()
        if isinstance(result, list):
            return '\n'.join(PaddleOCREngine._result_text(x) for x in result if x)
        if isinstance(result, dict):
            for key in ('rec_texts', 'text', 'texts'):
                value = result.get(key)
                if value:
                    if isinstance(value, (list, tuple)):
                        return '\n'.join(str(x) for x in value)
                    return str(value)
            for key in ('res', 'result', 'data'):
                if key in result:
                    text = PaddleOCREngine._result_text(result[key])
                    if text:
                        return text
        return str(result) if isinstance(result, str) else ''

    def recognize(self, image: np.ndarray | str | Path) -> OCRResult:
        try:
            array, path = _as_path_or_array(image)
            source = path if path else array
            results = self._ocr.predict(source)
            text = self._result_text(results).strip()
            return OCRResult(text=text, engine=self.name)
        except Exception as exc:
            return OCRResult(text='', engine=self.name, error=f'{type(exc).__name__}: {exc}')


def create_engine(name: str) -> OCREngine:
    normalized = name.lower().strip()
    if normalized in {'tesseract', 'tess'}:
        return TesseractEngine()
    if normalized in {'paddleocr', 'paddle'}:
        return PaddleOCREngine()
    raise ValueError(f'Engine OCR tidak dikenal: {name}. Pilih tesseract atau paddleocr.')
