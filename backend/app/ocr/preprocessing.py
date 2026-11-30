from dataclasses import dataclass
from typing import Any

import cv2
import numpy as np


@dataclass(frozen=True)
class PreprocessConfig:
    grayscale: bool = True
    denoise: bool = True
    deskew: bool = True
    adaptive_threshold: bool = True
    denoise_kernel: int = 3
    max_skew_degrees: float = 12.0


def _deskew(image: np.ndarray, max_skew_degrees: float) -> np.ndarray:
    gray = image if len(image.shape) == 2 else cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    coords = np.column_stack(np.where(gray < 245))
    if len(coords) < 50:
        return image
    angle = cv2.minAreaRect(coords.astype(np.float32))[-1]
    angle = -(90 + angle) if angle < -45 else -angle
    if abs(angle) < 0.1 or abs(angle) > max_skew_degrees:
        return image
    h, w = image.shape[:2]
    matrix = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
    return cv2.warpAffine(image, matrix, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def preprocess_image(image: np.ndarray, config: PreprocessConfig | None = None) -> np.ndarray:
    """Apply selected OCR preprocessing steps in a stable, deterministic order."""
    cfg = config or PreprocessConfig()
    result = image.copy()
    if cfg.grayscale and len(result.shape) == 3:
        result = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
    if cfg.denoise:
        kernel = max(3, int(cfg.denoise_kernel) | 1)
        result = cv2.medianBlur(result, kernel)
    if cfg.deskew:
        result = _deskew(result, cfg.max_skew_degrees)
    if cfg.adaptive_threshold:
        gray = result if len(result.shape) == 2 else cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)
        result = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 11
        )
    return result


def config_from_dict(values: dict[str, Any] | None) -> PreprocessConfig:
    values = values or {}
    allowed = {k: values[k] for k in ('grayscale', 'denoise', 'deskew', 'adaptive_threshold', 'denoise_kernel', 'max_skew_degrees') if k in values}
    return PreprocessConfig(**allowed)
