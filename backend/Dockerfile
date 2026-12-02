FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1 \
    PADDLEOCR_ENABLE_MKLDNN=false

WORKDIR /app

# Runtime libraries required by Tesseract, OpenCV, and PaddlePaddle CPU inference.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        libglib2.0-0 \
        libgl1 \
        libgomp1 \
        libsm6 \
        libxext6 \
        libxrender1 \
        tesseract-ocr \
        tesseract-ocr-ind \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN python -m pip install --upgrade pip setuptools wheel \
    && python -m pip install -r requirements.txt \
    && python -m pip check

# Fail the image build early if the Python 3.13 OCR stack cannot import.
RUN python -c "import cv2, paddle; from paddleocr import PaddleOCR; print('cv2', cv2.__version__); print('paddle', paddle.__version__); print('PaddleOCR import OK')"

COPY . .

CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"]
