"""Evaluate rule-based and LLM PO extraction against synthetic ground truth."""
from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path
from time import perf_counter

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / 'backend'
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))
from app.extraction.baseline import extract_rules
from app.extraction.extractor import LLMProvider, LLMSettings, POExtractor
from app.extraction.schema import PurchaseOrderExtraction, VendorExtraction, POItemExtraction
from app.ocr.engines import TesseractEngine
from app.ocr.pipeline import recognize_document

PROMPTS = ['zero_shot', 'few_shot', 'indonesian_rules']
FIELDS = ['no_po', 'tanggal_po', 'vendor.nama', 'vendor.alamat', 'items', 'subtotal', 'ppn', 'total', 'termin_pembayaran', 'tanggal_pengiriman']


def load_ground_truth(path: Path) -> PurchaseOrderExtraction:
    data = json.loads(path.read_text(encoding='utf-8'))
    return PurchaseOrderExtraction(
        no_po=data.get('no_po'),
        tanggal_po=data.get('tanggal_po'),
        vendor=VendorExtraction(nama=data.get('vendor'), alamat=data.get('vendor_alamat')),
        items=[POItemExtraction(**item) for item in data.get('items', [])],
        subtotal=data.get('subtotal'), ppn=data.get('ppn'), total=data.get('total'),
        termin_pembayaran=data.get('termin_pembayaran'), tanggal_pengiriman=data.get('tanggal_pengiriman'),
    )


def normalize(value):
    if value is None:
        return None
    if isinstance(value, Decimal):
        return str(value.normalize())
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, str):
        return ' '.join(value.lower().split())
    if isinstance(value, list):
        return [normalize(value_item) for value_item in value]
    if isinstance(value, dict):
        return {key: normalize(val) for key, val in value.items()}
    return value


def field_value(po: PurchaseOrderExtraction, field: str):
    if field == 'vendor.nama': return po.vendor.nama if po.vendor else None
    if field == 'vendor.alamat': return po.vendor.alamat if po.vendor else None
    if field == 'items':
        return [item.model_dump(mode='json') for item in po.items] if po.items is not None else None
    return getattr(po, field)


def field_counts(reference, prediction) -> tuple[int, int, int]:
    ref, pred = normalize(reference), normalize(prediction)
    if ref is not None and pred is not None and ref == pred: return 1, 0, 0
    if ref is not None and pred is None: return 0, 0, 1
    if ref is None and pred is not None: return 0, 1, 0
    if ref is not None and pred is not None: return 0, 1, 1
    return 0, 0, 0


def metrics(tp: int, fp: int, fn: int) -> tuple[float, float, float]:
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return precision, recall, f1


def evaluate(dataset_dir: Path, output_dir: Path, limit: int | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    output_dir.mkdir(parents=True, exist_ok=True)
    images = sorted((dataset_dir / 'png').glob('*.png'))
    if limit: images = images[:limit]
    tesseract = TesseractEngine()
    provider_error = None
    try:
        extractor = POExtractor(LLMProvider(LLMSettings.from_env()), max_retries=2)
    except Exception as exc:
        extractor = None
        provider_error = f'{type(exc).__name__}: {exc}'
        print(f'LLM provider unavailable: {provider_error}', flush=True)
    records = []
    field_accumulator: dict[tuple[str, str, str], dict[str, int]] = {}

    def record(method, prompt_version, doc_name, reference, prediction, elapsed_ms, error='', warnings=None):
        field_matches = {}
        exact = True
        for field in FIELDS:
            tp, fp, fn = field_counts(field_value(reference, field), field_value(prediction, field))
            acc = field_accumulator.setdefault((method, prompt_version or '', field), {'tp': 0, 'fp': 0, 'fn': 0})
            acc['tp'] += tp; acc['fp'] += fp; acc['fn'] += fn
            same = tp == 1 and fp == 0 and fn == 0 or (tp == 0 and fp == 0 and fn == 0 and normalize(field_value(reference, field)) is None)
            field_matches[field] = same
            exact = exact and same
        records.append({
            'file': doc_name, 'method': method, 'prompt_version': prompt_version or '',
            'exact_match': exact, 'elapsed_ms': elapsed_ms, 'error': error,
            'warning_count': len(warnings or []), 'warning_fields': '|'.join(x['field'] for x in (warnings or [])),
            **{f'{key}_match': value for key, value in field_matches.items()},
        })

    for index, image in enumerate(images, 1):
        truth = load_ground_truth(dataset_dir / 'ground_truth' / f'{image.stem}.json')
        ocr = recognize_document(image, tesseract, preprocess=False)
        started = perf_counter(); prediction = extract_rules(ocr.text); elapsed = round((perf_counter() - started) * 1000)
        record('regex', None, image.name, truth, prediction, ocr.elapsed_ms + elapsed, warnings=[])
        print(f'[{index}/{len(images)}] regex {image.name}', flush=True)
        for prompt_version in PROMPTS:
            if extractor is None:
                record('llm', prompt_version, image.name, truth, PurchaseOrderExtraction(), float('nan'), provider_error)
                continue
            prediction, info = extractor.extract(ocr.text, prompt_version)
            record('llm', prompt_version, image.name, truth, prediction, ocr.elapsed_ms + info['elapsed_ms'], info.get('error') or '', info.get('warnings'))
            print(f'[{index}/{len(images)}] llm/{prompt_version} {image.name} attempts={info["attempts"]} error={bool(info.get("error"))}', flush=True)

    detail = pd.DataFrame(records)
    summary_rows = []
    methods = [('regex', ''), *[('llm', version) for version in PROMPTS]]
    for method, prompt_version in methods:
        subset = detail[(detail.method == method) & (detail.prompt_version == prompt_version)]
        for field in FIELDS:
            acc = field_accumulator.get((method, prompt_version, field), {'tp': 0, 'fp': 0, 'fn': 0})
            precision, recall, f1 = metrics(acc['tp'], acc['fp'], acc['fn'])
            summary_rows.append({
                'method': method, 'prompt_version': prompt_version, 'field': field,
                'precision': precision, 'recall': recall, 'f1': f1,
                'support': acc['tp'] + acc['fn'], 'documents': len(subset),
                'exact_match_rate': subset.exact_match.mean() if len(subset) else float('nan'),
                'mean_elapsed_ms': subset.elapsed_ms.mean() if len(subset) else float('nan'),
                'errors': int((subset.error != '').sum()) if len(subset) else 0,
            })
    summary = pd.DataFrame(summary_rows)
    detail.to_csv(output_dir / 'extraction_results.csv', index=False, float_format='%.8f')
    summary.to_csv(output_dir / 'extraction_summary.csv', index=False, float_format='%.8f')
    return detail, summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--dataset-dir', type=Path, default=ROOT / 'dataset')
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'backend' / 'eval' / 'extraction_results')
    parser.add_argument('--limit', type=int, default=None)
    args = parser.parse_args()
    detail, summary = evaluate(args.dataset_dir, args.output_dir, args.limit)
    print('\n=== EXACT MATCH / METHOD ===')
    print(detail.groupby(['method', 'prompt_version'], dropna=False).agg(documents=('file', 'count'), exact_match_rate=('exact_match', 'mean'), mean_elapsed_ms=('elapsed_ms', 'mean'), errors=('error', lambda s: int((s != '').sum()))).to_string())
    print('\n=== FIELD SUMMARY ===')
    print(summary.to_string(index=False))
