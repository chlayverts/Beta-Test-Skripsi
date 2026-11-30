#!/usr/bin/env python3
"""Calculate SUS scores from a CSV with columns respondent_id,q1,...,q10."""
from __future__ import annotations
import argparse, csv, statistics
from pathlib import Path

def score(values: list[int]) -> float:
    if len(values) != 10 or any(v < 1 or v > 5 for v in values):
        raise ValueError('SUS membutuhkan tepat 10 jawaban bernilai 1 sampai 5.')
    contribution = sum(v - 1 if i % 2 == 0 else 5 - v for i, v in enumerate(values))
    return contribution * 2.5

def main() -> None:
    parser = argparse.ArgumentParser(description='Hitung skor System Usability Scale.')
    parser.add_argument('input_csv', type=Path)
    parser.add_argument('-o', '--output', type=Path, default=Path('sus_scores.csv'))
    args = parser.parse_args()
    scores: list[float] = []
    with args.input_csv.open(newline='', encoding='utf-8-sig') as src, args.output.open('w', newline='', encoding='utf-8') as dst:
        reader = csv.DictReader(src)
        fields = reader.fieldnames or []
        id_field = 'respondent_id' if 'respondent_id' in fields else fields[0]
        q_fields = [f'q{i}' for i in range(1, 11)]
        missing = [q for q in q_fields if q not in fields]
        if missing: raise ValueError(f'Kolom hilang: {", ".join(missing)}')
        writer = csv.writer(dst); writer.writerow(['respondent_id','sus_score'])
        for row in reader:
            value = score([int(row[q]) for q in q_fields]); scores.append(value); writer.writerow([row[id_field], f'{value:.2f}'])
    print(f'responden={len(scores)}')
    if scores: print(f'mean={statistics.mean(scores):.2f}; median={statistics.median(scores):.2f}; min={min(scores):.2f}; max={max(scores):.2f}')

if __name__ == '__main__': main()
