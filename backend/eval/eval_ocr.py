"""Evaluate OCR engines on the synthetic PNG dataset.

PNG is used intentionally: the synthetic PDFs are digitally generated and would be
short-circuited by the PyMuPDF digital-text path rather than exercising OCR.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / 'backend'
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))
from app.ocr.engines import create_engine
from app.ocr.pipeline import recognize_document
from app.ocr.preprocessing import PreprocessConfig


def normalize(text: str) -> str:
    text = text.lower().replace('\r', '\n')
    text = re.sub(r'[^\w\s.,:/%-]', ' ', text, flags=re.UNICODE)
    return re.sub(r'\s+', ' ', text).strip()


def distance(a: list[str], b: list[str]) -> int:
    previous = list(range(len(b) + 1))
    for i, left in enumerate(a, 1):
        current = [i]
        for j, right in enumerate(b, 1):
            current.append(min(current[-1] + 1, previous[j] + 1, previous[j - 1] + (left != right)))
        previous = current
    return previous[-1]


def error_rate(reference: str, hypothesis: str, unit: str) -> float:
    ref = normalize(reference)
    hyp = normalize(hypothesis)
    if unit == 'char':
        left, right = list(ref), list(hyp)
    else:
        left, right = ref.split(), hyp.split()
    if not left:
        return 0.0 if not right else 1.0
    return distance(left, right) / len(left)


def ground_truth_text(data: dict) -> str:
    lines = [
        f"purchase order {data['no_po']}",
        f"tanggal po {data['tanggal_po']}",
        f"vendor {data['vendor']}",
        f"alamat {data['vendor_alamat']}",
        f"termin pembayaran {data['termin_pembayaran']}",
        f"tanggal pengiriman {data['tanggal_pengiriman']}",
        "nama barang qty satuan harga satuan subtotal",
    ]
    for item in data['items']:
        lines.append(f"{item['nama_barang']} {item['qty']} {item['satuan']} {item['harga_satuan']} {item['subtotal']}")
    lines += [f"subtotal {data['subtotal']}", f"ppn {data['ppn']}", f"total {data['total']}"]
    return '\n'.join(lines)


def paddle_preflight(image: Path) -> tuple[bool, str]:
    """Probe PaddleOCR in a child process so a native crash cannot kill evaluation."""
    code = (
        "from paddleocr import PaddleOCR; "
        "o=PaddleOCR(use_doc_orientation_classify=False,use_doc_unwarping=False,use_textline_orientation=False); "
        f"list(o.predict({str(image)!r}))"
    )
    env = os.environ.copy()
    env['FLAGS_use_mkldnn'] = '0'
    env['PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK'] = 'True'
    completed = subprocess.run([sys.executable, '-c', code], env=env, capture_output=True, text=True)
    if completed.returncode == 0:
        return True, ''
    detail = (completed.stderr or completed.stdout).strip().splitlines()
    return False, f'PaddleOCR preflight gagal (returncode={completed.returncode}): {detail[-1] if detail else "tanpa detail"}'


def evaluate(dataset_dir: Path, output_dir: Path, limit: int | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    output_dir.mkdir(parents=True, exist_ok=True)
    images = sorted((dataset_dir / 'png').glob('*.png'))
    if limit:
        images = images[:limit]
    configurations = [('tesseract', False), ('tesseract', True), ('paddleocr', False), ('paddleocr', True)]
    rows = []
    for engine_name, use_preprocess in configurations:
        unavailable = None
        if engine_name == 'paddleocr':
            available, message = paddle_preflight(images[0]) if images else (False, 'Dataset kosong')
            if not available:
                unavailable = message
                print(f'WARNING: {message}', flush=True)
        engine = None if unavailable else create_engine(engine_name)
        for image_path in images:
            truth_path = dataset_dir / 'ground_truth' / f'{image_path.stem}.json'
            truth = json.loads(truth_path.read_text(encoding='utf-8'))
            reference = ground_truth_text(truth)
            if unavailable:
                result = None
            else:
                result = recognize_document(image_path, engine, preprocess=use_preprocess, preprocess_config=PreprocessConfig())
            rows.append({
                'file': image_path.name,
                'engine': engine_name,
                'preprocessing': use_preprocess,
                'cer': error_rate(reference, result.text, 'char') if result else float('nan'),
                'wer': error_rate(reference, result.text, 'word') if result else float('nan'),
                'elapsed_ms': result.elapsed_ms if result else float('nan'),
                'source_type': result.source_type if result else 'unavailable',
                'error': (result.error if result else unavailable) or '',
            })
            if result:
                print(f"{engine_name:10s} prep={str(use_preprocess):5s} {image_path.name} CER={rows[-1]['cer']:.4f} WER={rows[-1]['wer']:.4f}", flush=True)
    detail = pd.DataFrame(rows)
    summary = detail.groupby(['engine', 'preprocessing'], as_index=False).agg(
        documents=('file', 'count'), mean_cer=('cer', 'mean'), mean_wer=('wer', 'mean'),
        median_elapsed_ms=('elapsed_ms', 'median'), errors=('error', lambda x: int((x != '').sum()))
    )
    detail.to_csv(output_dir / 'ocr_results.csv', index=False, float_format='%.8f')
    summary.to_csv(output_dir / 'ocr_summary.csv', index=False, float_format='%.8f')
    plot_df = summary.dropna(subset=['mean_cer', 'mean_wer']).copy()
    plot_df['configuration'] = plot_df.apply(
        lambda row: row['engine'] + (' + preprocessing' if row['preprocessing'] else ' (raw)'), axis=1
    )
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    axes[0].bar(plot_df['configuration'], plot_df['mean_cer'], color=['#94a3b8', '#2563eb', '#64748b', '#7c3aed'])
    axes[0].set_title('Rata-rata CER (lebih rendah lebih baik)'); axes[0].set_ylabel('CER'); axes[0].tick_params(axis='x', rotation=25)
    axes[1].bar(plot_df['configuration'], plot_df['mean_wer'], color=['#94a3b8', '#2563eb', '#64748b', '#7c3aed'])
    axes[1].set_title('Rata-rata WER (lebih rendah lebih baik)'); axes[1].set_ylabel('WER'); axes[1].tick_params(axis='x', rotation=25)
    fig.suptitle('Evaluasi OCR Dataset PO Sintetis')
    fig.tight_layout()
    fig.savefig(output_dir / 'ocr_comparison.png', dpi=160, bbox_inches='tight')
    plt.close(fig)
    return detail, summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--dataset-dir', type=Path, default=ROOT / 'dataset')
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'backend' / 'eval' / 'results')
    parser.add_argument('--limit', type=int, default=None, help='Batasi jumlah dokumen untuk smoke test')
    args = parser.parse_args()
    _, summary = evaluate(args.dataset_dir, args.output_dir, args.limit)
    print('\n=== SUMMARY ===')
    print(summary.to_string(index=False))
